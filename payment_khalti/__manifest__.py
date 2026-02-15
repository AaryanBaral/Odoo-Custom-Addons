# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Payment Provider: Khalti',
    'version': '1.0',
    'category': 'Accounting/Payment Providers',
    'sequence': 360,
    'summary': "Khalti ePayment (Nepal) payment provider for online payments.",
    'description': " ",  # Non-empty string to avoid loading the README file.
    'depends': ['payment','website_sale'],
    'data': [
        'views/payment_form_templates.xml',
        'views/payment_provider_views.xml',
        'views/payment_transaction_views.xml',
        'data/payment_provider_data.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
    'author': 'Aaryan Baral',
    'license': 'LGPL-3',
}
