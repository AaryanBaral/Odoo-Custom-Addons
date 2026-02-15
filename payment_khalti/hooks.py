# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""Module install/uninstall hooks.

These hooks are **required** for a payment provider module to be fully functional.

Odoo's `payment` framework maintains a set of *template* provider records (and the
corresponding method lines) and `setup_provider()` is the helper that:
  - activates the provider record for the current DB,
  - creates/updates the payment method lines so the method becomes "Available",
  - ensures the provider is properly registered.

PayPal does the same in `payment_paypal`.
"""

from odoo.addons.payment import setup_provider, reset_payment_provider


def post_init_hook(env):
    """Run after module installation."""
    setup_provider(env, 'khalti')

    provider = env['payment.provider'].search([('code', '=', 'khalti')], limit=1)
    method = env['payment.method'].search([('code', '=', 'khalti')], limit=1)
    if provider and method and method not in provider.payment_method_ids:
        provider.write({'payment_method_ids': [(4, method.id)]})


def uninstall_hook(env):
    """Run on module uninstallation."""
    reset_payment_provider(env, 'khalti')
