from odoo import api, fields, models
from odoo.exceptions import ValidationError
from ..utils.nepali_date import ad_datetime_to_bs_str, bs_str_apply_to_ad_datetime

class SaleOrder(models.Model):
    _inherit = "sale.order"

    date_order_bs = fields.Char(
        string="Order Date (BS)",
        compute="_compute_date_order_bs",
        inverse="_inverse_date_order_bs",
        store=False,
        readonly=False,
    )

    @api.depends("date_order")
    def _compute_date_order_bs(self):
        for rec in self:
            rec.date_order_bs = ad_datetime_to_bs_str(rec.date_order) if rec.date_order else False

    def _inverse_date_order_bs(self):
        for rec in self:
            if not rec.date_order_bs:
                continue
            try:
                rec.date_order = bs_str_apply_to_ad_datetime(rec.date_order, rec.date_order_bs)
            except ValueError as e:
                raise ValidationError(str(e))

    @api.onchange("date_order")
    def _onchange_date_order(self):
        for rec in self:
            rec.date_order_bs = ad_datetime_to_bs_str(rec.date_order) if rec.date_order else False

    @api.onchange("date_order_bs")
    def _onchange_date_order_bs(self):
        for rec in self:
            if not rec.date_order_bs:
                continue
            try:
                rec.date_order = bs_str_apply_to_ad_datetime(rec.date_order, rec.date_order_bs)
            except ValueError as e:
                raise ValidationError(str(e))
