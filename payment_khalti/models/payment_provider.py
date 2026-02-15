# Part of Odoo. See LICENSE file for full copyright and licensing details.

import json

from odoo import _, fields, models
from odoo.exceptions import ValidationError

from odoo.addons.payment.logging import get_payment_logger
from odoo.addons.payment_khalti import const
from werkzeug.urls import url_join


_logger = get_payment_logger(__name__)


class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(
        selection_add=[(const.PROVIDER_CODE, "Khalti")],
        ondelete={const.PROVIDER_CODE: 'set default'},
    )

    khalti_secret_key = fields.Char(
        string="Khalti Secret Key",
        required_if_provider=const.PROVIDER_CODE,
        groups='base.group_system',
        copy=False,
    )

    # === BUSINESS METHODS === #

    def _get_supported_currencies(self):
        """Override of `payment` to return supported currencies."""
        currencies = super()._get_supported_currencies()
        if self.code == const.PROVIDER_CODE:
            # Khalti is intended for Nepal (NPR). You can relax this if your contract supports others.
            return currencies.filtered(lambda c: c.name == 'NPR')
        return currencies

    def _get_default_payment_method_codes(self):
        default_codes = super()._get_default_payment_method_codes()
        if self.code == const.PROVIDER_CODE:
            return const.DEFAULT_PAYMENT_METHOD_CODES
        return default_codes


    def _get_redirect_form_view(self, is_validation=False):
        """Override to use our redirect form template."""
        self.ensure_one()
        if self.code != const.PROVIDER_CODE:
            return super()._get_redirect_form_view(is_validation=is_validation)
        return self.env.ref('payment_khalti.redirect_form')

    # === API HELPERS (used by payment.transaction._send_api_request) === #

    def _build_request_url(self, endpoint, **kwargs):
        """Override of `payment` to build the API URL."""
        self.ensure_one()
        if self.code != const.PROVIDER_CODE:
            return super()._build_request_url(endpoint, **kwargs)

        base = const.KHALTI_API_URLS['test'] if self.state == 'test' else const.KHALTI_API_URLS['enabled']
        _logger.info("Khalti API request url=%s state=%s", url_join(base, endpoint), self.state)
        return url_join(base, endpoint)

    def _build_request_headers(self, *args, idempotency_key=None, **kwargs):
        """Override of `payment` to build the API request headers."""
        self.ensure_one()
        if self.code != const.PROVIDER_CODE:
            return super()._build_request_headers(*args, idempotency_key=idempotency_key, **kwargs)

        if not self.khalti_secret_key:
            raise ValidationError(_("Please configure the Khalti Secret Key on the provider."))
        headers = {
            'Authorization': f"Key {self.khalti_secret_key}",
            'Content-Type': 'application/json',
        }

        # Khalti does not document idempotency headers like PayPal, but Odoo's
        # framework can pass an `idempotency_key` for retry-safe requests.
        # We accept it to avoid crashes and (optionally) forward it.
        if idempotency_key:
            headers['Idempotency-Key'] = idempotency_key
        return headers

    def _parse_response_error(self, response):
        """Override of `payment` to parse Khalti API errors."""
        self.ensure_one()
        if self.code != const.PROVIDER_CODE:
            return super()._parse_response_error(response)

        # Khalti returns JSON with validation errors, often including `error_key`.
        try:
            payload = response.json()
        except Exception:
            return _("Khalti returned an invalid response: %s") % response.text

        # Try common patterns from Khalti docs:
        #  - { "error_key": "...", "field": ["..."] }
        if isinstance(payload, dict):
            if 'detail' in payload:
                return payload['detail']
            if 'error_key' in payload:
                # Keep it readable
                return json.dumps(payload, ensure_ascii=False)
        return json.dumps(payload, ensure_ascii=False)
