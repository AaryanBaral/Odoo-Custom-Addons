# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError

from ..utils.nepali_date import ad_datetime_to_bs_str, bs_str_apply_to_ad_datetime


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    date_order_bs = fields.Char(
        string="Order Date (BS)",
        compute="_compute_date_order_bs",
        inverse="_inverse_date_order_bs",
        store=False,
        readonly=False,
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # When opening a NEW RFQ, date_order may already have a default value
        if "date_order_bs" in fields_list and res.get("date_order"):
            dt = fields.Datetime.from_string(res["date_order"])
            res["date_order_bs"] = ad_datetime_to_bs_str(dt) if dt else False
        return res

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

    # AD -> BS (live)
    @api.onchange("date_order")
    def _onchange_date_order(self):
        for rec in self:
            rec.date_order_bs = ad_datetime_to_bs_str(rec.date_order) if rec.date_order else False

    # BS -> AD (live)
    @api.onchange("date_order_bs")
    def _onchange_date_order_bs(self):
        for rec in self:
            if not rec.date_order_bs:
                return
            try:
                rec.date_order = bs_str_apply_to_ad_datetime(rec.date_order, rec.date_order_bs)
            except ValueError as e:
                raise ValidationError(str(e))
