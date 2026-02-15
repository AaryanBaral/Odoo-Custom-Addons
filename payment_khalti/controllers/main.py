# Part of Odoo. See LICENSE file for full copyright and licensing details.

import pprint

from odoo import http
from odoo.http import request
from odoo.exceptions import ValidationError

from odoo.addons.payment.logging import get_payment_logger

_logger = get_payment_logger(__name__)


class KhaltiController(http.Controller):
    _return_url = '/payment/khalti/return'

    @http.route(_return_url, type='http', auth='public', methods=['GET'], csrf=False)
    def khalti_return(self, **data):
      _logger.info("Khalti return data:\n%s", pprint.pformat(data))

      tx_sudo = request.env['payment.transaction'].sudo()._search_by_reference(
          'khalti', data
      )
      if not tx_sudo:
          _logger.error("No transaction found for Khalti return")
          return request.redirect('/payment/status')

      try:
          tx_sudo._process('khalti', data)
      except ValidationError:
          _logger.exception("Failed to process Khalti payment")

      return request.redirect('/payment/status')

