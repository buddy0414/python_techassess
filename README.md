# Buckzy API Python SDK

A comprehensive Python SDK for the Buckzy Payment API, providing access to cross-border payment services, customer management, and financial operations.

## Features

The Buckzy API SDK provides access to all major Buckzy API endpoints:

- **Entity Documents Management** - Upload, manage, and track documents
- **Customer Management** - Create and manage individual and corporate customers
- **SPOT Rates** - Get real-time exchange rates and currency conversion
- **Account Management** - Manage Buckzy accounts, balances, and transactions
- **Payout Transactions** - Create and manage cross-border payments

## Installation

```bash
pip install buckzy-api
```

Or install from source:

```bash
git clone https://github.com/your-org/buckzy-api-python
cd buckzy-api-python
pip install -e .
```

## Quick Start

### 1. Set up your credentials

Create a `.env` file with your Buckzy API credentials:

```env
BUCKZY_CLIENT_ID=your_client_id
BUCKZY_CLIENT_SECRET=your_client_secret
BUCKZY_API_KEY=your_api_key
BUCKZY_SANDBOX=true
```

### 2. Initialize the client

```python
from buckzy_api import BuckzyClient

# Initialize from environment variables
client = BuckzyClient.from_env()

# Or initialize with explicit parameters
client = BuckzyClient(
    client_id="your_client_id",
    client_secret="your_client_secret",
    api_key="your_api_key",
    sandbox=True
)
```

### 3. Basic usage

```python
# Check API health
health = client.health_check()
print(f"API Status: {health['status']}")

# Get current exchange rates
rates = client.spot_rates.get_spot_rates(
    base_currency="USD",
    target_currencies=["EUR", "GBP", "JPY"]
)

# Create an individual customer
customer = client.customers.create_individual_customer(
    first_name="John",
    last_name="Doe",
    email="john.doe@example.com",
    phone="+1234567890",
    date_of_birth="1990-01-15",
    nationality="US",
    address={
        "street1": "123 Main St",
        "city": "New York",
        "state": "NY",
        "postal_code": "10001",
        "country": "US"
    },
    identification={
        "type": "passport",
        "number": "A12345678",
        "issuing_country": "US",
        "expiry_date": "2030-12-31"
    }
)

# Create a payout
payout = client.payouts.create_payout(
    source_account_id="acc_123456",
    amount=1000,
    source_currency="USD",
    destination_currency="EUR",
    beneficiary={
        "type": "individual",
        "name": "Jane Smith",
        "email": "jane@example.com",
        "address": {
            "street1": "456 Oak Ave",
            "city": "London",
            "country": "GB"
        },
        "bank_details": {
            "account_number": "12345678",
            "sort_code": "12-34-56",
            "bank_name": "Example Bank"
        }
    },
    purpose_of_payment="Service payment"
)
```

## API Reference

### Client Initialization

```python
client = BuckzyClient(
    client_id="your_client_id",           # Required
    client_secret="your_client_secret",   # Required  
    api_key="your_api_key",              # Optional
    username="your_username",            # Optional
    password="your_password",            # Optional
    creditor_reference_id="cred_123",    # Optional
    creditor_account_reference_id="acc_456", # Optional
    sandbox=True,                        # Optional, default: True
    timeout=30,                          # Optional, default: 30
    max_retries=3,                       # Optional, default: 3
    retry_backoff_factor=0.3            # Optional, default: 0.3
)
```

### Entity Documents API

```python
# Upload a document
document = client.entity_documents.upload_document(
    entity_id="entity_123",
    document_type="passport",
    file_path="/path/to/document.pdf",
    description="Customer passport copy"
)

# List documents
documents = client.entity_documents.list_documents(
    entity_id="entity_123",
    document_type="passport",
    status="approved"
)

# Get document details
document = client.entity_documents.get_document("doc_123")

# Download document
content = client.entity_documents.download_document("doc_123")
```

### Customer Management API

```python
# Create individual customer
customer = client.customers.create_individual_customer(
    first_name="John",
    last_name="Doe",
    email="john@example.com",
    # ... other required fields
)

# Create corporate customer  
customer = client.customers.create_corporate_customer(
    company_name="Acme Corp",
    legal_name="Acme Corporation Inc",
    registration_number="123456789",
    # ... other required fields
)

# Get customer
customer = client.customers.get_customer("cust_123")

# Update customer
client.customers.update_customer("cust_123", {
    "email": "newemail@example.com"
})

# Start verification
verification = client.customers.verify_customer(
    customer_id="cust_123",
    verification_type="identity",
    verification_data={}
)
```

### SPOT Rates API

```python
# Get current rates
rates = client.spot_rates.get_spot_rates(
    base_currency="USD",
    target_currencies=["EUR", "GBP"]
)

# Convert currency
conversion = client.spot_rates.convert_currency(
    from_currency="USD",
    to_currency="EUR", 
    amount=1000,
    include_fees=True
)

# Get rate history
history = client.spot_rates.get_rate_history(
    from_currency="USD",
    to_currency="EUR",
    start_date="2024-01-01",
    end_date="2024-01-31"
)

# Create rate alert
alert = client.spot_rates.create_rate_alert(
    from_currency="USD",
    to_currency="EUR",
    target_rate=1.10,
    condition="below"
)
```

### Account Management API

```python
# Create account
account = client.accounts.create_account(
    customer_id="cust_123",
    account_type="business",
    currency="USD",
    account_name="Business USD Account"
)

# Get account balance
balance = client.accounts.get_account_balance("acc_123")

# Get transactions
transactions = client.accounts.get_account_transactions(
    account_id="acc_123",
    start_date="2024-01-01",
    transaction_type="credit"
)

# Internal transfer
transfer = client.accounts.internal_transfer(
    from_account_id="acc_123",
    to_account_id="acc_456", 
    amount=500,
    currency="USD"
)
```

### Payouts API

```python
# Estimate payout
estimate = client.payouts.estimate_payout(
    amount=1000,
    source_currency="USD",
    destination_currency="EUR",
    destination_country="DE"
)

# Create payout
payout = client.payouts.create_payout(
    source_account_id="acc_123",
    amount=1000,
    source_currency="USD",
    destination_currency="EUR",
    beneficiary={
        "type": "individual",
        "name": "John Doe",
        # ... beneficiary details
    },
    purpose_of_payment="Service payment"
)

# Get payout status
status = client.payouts.get_payout_status("payout_123")

# Cancel payout
client.payouts.cancel_payout("payout_123", reason="Customer request")

# Track payout
tracking = client.payouts.track_payout("payout_123")
```

## Error Handling

The SDK provides specific exception types for different error scenarios:

```python
from buckzy_api.exceptions import (
    BuckzyAPIError,
    BuckzyAuthenticationError,
    BuckzyValidationError,
    BuckzyRateLimitError,
    BuckzyServerError
)

try:
    customer = client.customers.get_customer("invalid_id")
except BuckzyAuthenticationError:
    print("Authentication failed - check your credentials")
except BuckzyValidationError as e:
    print(f"Validation error: {e.message}")
    print(f"Details: {e.details}")
except BuckzyRateLimitError as e:
    print(f"Rate limit exceeded. Retry after: {e.retry_after} seconds")
except BuckzyServerError:
    print("Server error - please try again later")
except BuckzyAPIError as e:
    print(f"API error: {e}")
```

## Configuration

### Environment Variables

- `BUCKZY_CLIENT_ID` - OAuth2 client ID (required)
- `BUCKZY_CLIENT_SECRET` - OAuth2 client secret (required)
- `BUCKZY_API_KEY` - API key for requests (optional)
- `BUCKZY_USERNAME` - Username for authentication (optional)
- `BUCKZY_PASSWORD` - Password for authentication (optional)
- `BUCKZY_CREDITOR_REFERENCE_ID` - Creditor reference ID (optional)
- `BUCKZY_CREDITOR_ACCOUNT_REFERENCE_ID` - Creditor account reference ID (optional)
- `BUCKZY_SANDBOX` - Use sandbox environment (default: true)

### Context Manager

The client can be used as a context manager to ensure proper cleanup:

```python
with BuckzyClient.from_env() as client:
    rates = client.spot_rates.get_spot_rates()
    # Client session will be automatically closed
```

## Examples

See the `examples/` directory for complete examples:

- `basic_usage.py` - Basic SDK functionality
- `corporate_customer_example.py` - Corporate customer management
- `.env.example` - Environment configuration template

## Requirements

- Python 3.7+
- requests >= 2.28.0
- urllib3 >= 1.26.0

## Development

### Setup

```bash
git clone https://github.com/your-org/buckzy-api-python
cd buckzy-api-python
pip install -e ".[dev]"
```

### Testing

```bash
pytest tests/ -v --cov=buckzy_api
```

### Code Quality

```bash
black buckzy_api/
flake8 buckzy_api/
mypy buckzy_api/
```

## Support

For API documentation and support:
- [Buckzy API Documentation](https://docs-api.buckzy.net/)
- [Support Portal](https://support.buckzy.net/)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes and version history. 