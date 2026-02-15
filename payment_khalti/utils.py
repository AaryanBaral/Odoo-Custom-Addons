# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import ValidationError
from odoo.tools import float_round

def to_paisa(amount, currency):
    """Convert an Odoo amount to paisa (integer minor unit).

    Khalti expects `amount` in paisa (integer). See Khalti Web Checkout docs.
    """
    # Most NPR configs use 2 decimal digits.
    # Use currency rounding to avoid float issues.
    rounded = float_round(amount, precision_rounding=currency.rounding)
    return int(round(rounded * 100))

def from_paisa(paisa):
    """Convert paisa (int/str) to major units (float)."""
    return float(paisa) / 100.0

def validate_npr_currency(currency):
    """Optional guard: Khalti is intended for NPR transactions."""
    if currency.name not in ('NPR',):
        raise ValidationError(
            "Khalti only supports NPR currency in this integration. "
            "Please use NPR or adapt the module if your contract supports other currencies."
        )
