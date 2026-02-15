# Part of Odoo. See LICENSE file for full copyright and licensing details.

# Provider code
PROVIDER_CODE = 'khalti'

# API base URLs (Khalti ePayment / KPG-2)
# Docs: Sandbox https://dev.khalti.com/api/v2/ ; Production https://khalti.com/api/v2/
KHALTI_API_URLS = {
    'test': 'https://dev.khalti.com/api/v2/',
    'enabled': 'https://dev.khalti.com/api/v2/',
}

# Khalti ePayment endpoints
INITIATE_ENDPOINT = 'epayment/initiate/'
LOOKUP_ENDPOINT = 'epayment/lookup/'

# Khalti statuses returned in return_url / lookup responses
STATUS_COMPLETED = 'Completed'
STATUS_PENDING = 'Pending'
STATUS_INITIATED = 'Initiated'
STATUS_REFUNDED = 'Refunded'
STATUS_PARTIALLY_REFUNDED = 'Partially Refunded'
STATUS_EXPIRED = 'Expired'
STATUS_USER_CANCELED = 'User canceled'
STATUS_FAILED = 'Failed'  # Mentioned in docs as failure category

SUCCESS_STATUSES = {STATUS_COMPLETED}
PENDING_STATUSES = {STATUS_PENDING, STATUS_INITIATED}
FAILURE_STATUSES = {STATUS_EXPIRED, STATUS_USER_CANCELED, STATUS_FAILED}

PROVIDER_CODE = 'khalti'

DEFAULT_PAYMENT_METHOD_CODES = {
    'khalti',
}

