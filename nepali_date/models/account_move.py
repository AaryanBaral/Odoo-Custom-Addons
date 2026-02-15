# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError

from ..utils.nepali_date import ad_date_to_bs_str, bs_str_to_ad_date


class AccountMove(models.Model):
    _inherit = "account.move"

    date_bs = fields.Char(
        string="Accounting Date (BS)",
        compute="_compute_date_bs",
        inverse="_inverse_date_bs",
        store=False,
        readonly=False,
    )

    invoice_date_bs = fields.Char(
        string="Invoice Date (BS)",
        compute="_compute_invoice_date_bs",
        inverse="_inverse_invoice_date_bs",
        store=False,
        readonly=False,
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)

        # NEW move default
        if "date_bs" in fields_list and res.get("date"):
            d = fields.Date.from_string(res["date"])
            res["date_bs"] = ad_date_to_bs_str(d) if d else False

        # NEW invoice default
        if "invoice_date_bs" in fields_list and res.get("invoice_date"):
            d = fields.Date.from_string(res["invoice_date"])
            res["invoice_date_bs"] = ad_date_to_bs_str(d) if d else False

        return res

    # ---------- Accounting Date ----------
    @api.depends("date")
    def _compute_date_bs(self):
        for rec in self:
            rec.date_bs = ad_date_to_bs_str(rec.date) if rec.date else False

    def _inverse_date_bs(self):
        for rec in self:
            if not rec.date_bs:
                continue
            try:
                rec.date = bs_str_to_ad_date(rec.date_bs)
            except ValueError as e:
                raise ValidationError(str(e))

    @api.onchange("date")
    def _onchange_date(self):
        for rec in self:
            rec.date_bs = ad_date_to_bs_str(rec.date) if rec.date else False

    @api.onchange("date_bs")
    def _onchange_date_bs(self):
        for rec in self:
            if not rec.date_bs:
                return
            try:
                rec.date = bs_str_to_ad_date(rec.date_bs)
            except ValueError as e:
                raise ValidationError(str(e))

    # ---------- Invoice Date ----------
    @api.depends("invoice_date")
    def _compute_invoice_date_bs(self):
        for rec in self:
            rec.invoice_date_bs = ad_date_to_bs_str(rec.invoice_date) if rec.invoice_date else False

    def _inverse_invoice_date_bs(self):
        for rec in self:
            if not rec.invoice_date_bs:
                continue
            try:
                rec.invoice_date = bs_str_to_ad_date(rec.invoice_date_bs)
            except ValueError as e:
                raise ValidationError(str(e))

    @api.onchange("invoice_date")
    def _onchange_invoice_date(self):
        for rec in self:
            rec.invoice_date_bs = ad_date_to_bs_str(rec.invoice_date) if rec.invoice_date else False

    @api.onchange("invoice_date_bs")
    def _onchange_invoice_date_bs(self):
        for rec in self:
            if not rec.invoice_date_bs:
                return
            try:
                rec.invoice_date = bs_str_to_ad_date(rec.invoice_date_bs)
            except ValueError as e:
                raise ValidationError(str(e))
