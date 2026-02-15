# Part of Odoo. See LICENSE file for full copyright and licensing details.

import pprint

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from werkzeug.urls import url_join

from odoo.addons.payment import utils as payment_utils

from odoo.addons.payment.logging import get_payment_logger
from odoo.addons.payment_khalti import const, utils as khalti_utils
from urllib.parse import urlsplit, parse_qs, urlunsplit



_logger = get_payment_logger(__name__)


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    khalti_pidx = fields.Char(string="khalti_pidx", readonly=True, copy=False)
    khalti_transaction_id = fields.Char(string="khalti_transaction_id", readonly=True, copy=False)

    # === PROCESSING VALUES === #

    def _get_specific_processing_values(self, processing_values):
        """Override of `payment` to return Khalti-specific processing values."""
        if self.provider_code != const.PROVIDER_CODE:
            return super()._get_specific_processing_values(processing_values)

        self.ensure_one()
        provider = self.provider_id

        # Optional guard: Khalti is intended for NPR.
        khalti_utils.validate_npr_currency(self.currency_id)

        base_url = self.get_base_url()
        return_url = url_join(base_url, '/payment/khalti/return')
        website_url = base_url

        payload = {
            'return_url': return_url,
            'website_url': website_url,
            'amount': khalti_utils.to_paisa(self.amount, self.currency_id),
            'purchase_order_id': self.reference,
            'purchase_order_name': self.reference,
            'customer_info': {
                'name': self.partner_name or '',
                'email': self.partner_email or '',
                'phone': self.partner_phone or self.partner_mobile or '',
            },
            # You can optionally pass merchant_* meta fields; Khalti returns them back on success.
            'merchant_extra': f"odoo_tx:{self.id}",
        }

        _logger.info("Khalti initiate payload for tx %s:\n%s", self.reference, pprint.pformat(payload))

        idempotency_key = payment_utils.generate_idempotency_key(
            self, scope='payment_request_initiate'
        )
        try:
            initiate_resp = self._send_api_request(
                'POST', const.INITIATE_ENDPOINT, json=payload, idempotency_key=idempotency_key
            )
        except ValidationError as e:
            self._set_error(str(e))
            return {}

        # Expected response includes pidx and payment_url; redirect user to payment_url. (Khalti docs)
        pidx = initiate_resp.get('pidx')
        payment_url = initiate_resp.get('payment_url')
        if not pidx or not payment_url:
            self._set_error(_("Khalti initiate did not return pidx/payment_url. Response: %s") % initiate_resp)
            return {}

        self.khalti_pidx = pidx
        self.provider_reference = pidx  # provider-side reference

        return {
            'khalti_pidx': pidx,
            'khalti_payment_url': payment_url,
        }

    def _get_specific_rendering_values(self, processing_values):
        rendering_values = super()._get_specific_rendering_values(processing_values)
        if self.provider_code != const.PROVIDER_CODE:
            return rendering_values

        payment_url = processing_values.get('khalti_payment_url') or ''
        parts = urlsplit(payment_url)
        qs = parse_qs(parts.query)

        pidx = (qs.get('pidx') or [None])[0] or processing_values.get('khalti_pidx') or self.khalti_pidx
        action_url = urlunsplit((parts.scheme, parts.netloc, parts.path or '/', '', ''))

        return {
            'action_url': action_url,   # e.g. https://test-pay.khalti.com/
            'pidx': pidx,               # the important bit
            'method': 'get',
        }

    # === FEEDBACK DATA EXTRACTION === #

    @api.model
    def _extract_reference(self, provider_code, payment_data):
        """Override of `payment` to extract the reference from the feedback data.

        Odoo's payment framework (v17+) calls this as a model method with `provider_code`.
        """
        if provider_code != const.PROVIDER_CODE:
            return super()._extract_reference(provider_code, payment_data)
        # Khalti sends back purchase_order_id in return_url parameters.
        return payment_data.get('purchase_order_id')

    def _extract_amount_data(self, payment_data):
        if self.provider_code != const.PROVIDER_CODE:
            return super()._extract_amount_data(payment_data)

        # Khalti returns amount in paisa in callback/lookup.
        paisa = payment_data.get('amount') or payment_data.get('total_amount')
        if paisa is None:
            return {}
        return {
            'amount': khalti_utils.from_paisa(paisa),
            'currency_code': 'NPR',  # Khalti is intended for NPR; adjust if needed.
        }

    # === TRANSACTION STATE UPDATES === #

    def _apply_updates(self, payment_data):
        """Override of `payment` to update the tx based on Khalti feedback + lookup verification."""
        if self.provider_code != const.PROVIDER_CODE:
            return super()._apply_updates(payment_data)

        # If the customer comes back without data, they likely abandoned the payment.
        if not payment_data:
            self._set_canceled(state_message=_("The customer left the payment page."))
            return

        self.ensure_one()

        # Keep fields from the return callback if present.
        self.khalti_pidx = payment_data.get('pidx') or self.khalti_pidx
        self.khalti_transaction_id = (
            payment_data.get('transaction_id')
            or payment_data.get('tidx')
            or self.khalti_transaction_id
        )

        # Always verify using lookup API (Khalti docs recommend final validation via lookup).
        pidx = self.khalti_pidx or payment_data.get('pidx')
        if not pidx:
            raise ValidationError(_("Missing pidx in Khalti callback data."))

        lookup_payload = {'pidx': pidx}
        _logger.info("Khalti lookup payload for tx %s: %s", self.reference, lookup_payload)

        lookup_data = self._send_api_request('POST', const.LOOKUP_ENDPOINT, json=lookup_payload)
        _logger.info("Khalti lookup response for tx %s:\n%s", self.reference, pprint.pformat(lookup_data))

        status = lookup_data.get('status') or payment_data.get('status')
        total_amount = lookup_data.get('total_amount')
        transaction_id = lookup_data.get('transaction_id') or self.khalti_transaction_id

        # Update references
        self.khalti_transaction_id = transaction_id or self.khalti_transaction_id
        self.provider_reference = pidx

        # Basic amount check (optional but recommended).
        if total_amount is not None:
            expected_paisa = khalti_utils.to_paisa(self.amount, self.currency_id)
            if int(total_amount) != int(expected_paisa):
                raise ValidationError(_(
                    "Khalti amount mismatch. Expected %s paisa, got %s paisa."
                ) % (expected_paisa, total_amount))

        # Map status to Odoo tx state.
        if status in const.SUCCESS_STATUSES:
            self._set_done()
        elif status in const.PENDING_STATUSES:
            self._set_pending()
        elif status in const.FAILURE_STATUSES:
            self._set_canceled()
        else:
            # Unknown status: keep pending and log it.
            _logger.warning("Unknown Khalti status '%s' for tx %s; keeping pending.", status, self.reference)
            self._set_pending()
