# -*- coding: utf-8 -*-
{
    "name": "Nepali Dual Date (AD/BS) for Accounting/Sales/Purchase",
    "version": "19.0.1.0.0",
    "category": "Localization",
    "summary": "Show and edit Nepali (BS) dates linked with English (AD) dates without storing BS",
    "depends": ["web", "account", "sale", "purchase"],
    "data": [
        "views/account_move_views.xml",
        "views/sale_order_views.xml",
        "views/purchase_order_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "nepali_date/static/src/js/nepali_bs_date_field.js",
            "nepali_date/static/src/xml/nepali_bs_date_field.xml",
        ],
    },
    "installable": True,
    "application": False,
}
