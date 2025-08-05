#!/usr/bin/env python3
"""
Basic usage example for Buckzy API SDK

This example demonstrates the basic functionality of the Buckzy API SDK:
- Authentication
- Customer management
- Account operations
- SPOT rates
- Payouts
"""

import os
from datetime import date
from buckzy_api import BuckzyClient
from buckzy_api.exceptions import BuckzyAPIError

def main():
    """Main example function"""
    
    # Initialize client from environment variables
    try:
        client = BuckzyClient.from_env()
        print("✓ Successfully initialized Buckzy client from environment variables")
    except ValueError as e:
        print(f"❌ Error: {e}")
        print("Please set the required environment variables:")
        print("- BUCKZY_CLIENT_ID")
        print("- BUCKZY_CLIENT_SECRET")
        print("- BUCKZY_API_KEY (optional)")
        return
    
    # Alternative: Initialize client with explicit parameters
    # client = BuckzyClient(
    #     client_id="your_client_id",
    #     client_secret="your_client_secret",
    #     api_key="your_api_key",
    #     sandbox=True  # Use sandbox environment
    # )
    
    try:
        # 1. Check API health
        print("\n1. Checking API health...")
        health = client.health_check()
        print(f"API Status: {health['status']}")
        
        # 2. Create an individual customer
        print("\n2. Creating an individual customer...")
        customer_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "phone": "+1234567890",
            "date_of_birth": date(1990, 1, 15),
            "nationality": "US",
            "address": {
                "street1": "123 Main St",
                "city": "New York",
                "state": "NY",
                "postal_code": "10001",
                "country": "US"
            },
            "identification": {
                "type": "passport",
                "number": "A12345678",
                "issuing_country": "US",
                "expiry_date": "2030-12-31"
            }
        }
        
        customer = client.customers.create_individual_customer(**customer_data)
        customer_id = customer["data"]["customer_id"]
        print(f"✓ Created customer: {customer_id}")
        
        # 3. Create an account for the customer
        print("\n3. Creating an account...")
        account = client.accounts.create_account(
            customer_id=customer_id,
            account_type="personal",
            currency="USD",
            account_name="John's USD Account",
            description="Personal USD account for John Doe"
        )
        account_id = account["data"]["account_id"]
        print(f"✓ Created account: {account_id}")
        
        # 4. Get account balance
        print("\n4. Checking account balance...")
        balance = client.accounts.get_account_balance(account_id)
        print(f"Account balance: {balance['data']['available_balance']} {balance['data']['currency']}")
        
        # 5. Get current spot rates
        print("\n5. Getting SPOT rates...")
        rates = client.spot_rates.get_spot_rates(
            base_currency="USD",
            target_currencies=["EUR", "GBP", "JPY"]
        )
        print("Current rates:")
        for rate in rates["data"]["rates"]:
            print(f"  {rate['currency_pair']}: {rate['rate']}")
        
        # 6. Convert currency
        print("\n6. Converting currency...")
        conversion = client.spot_rates.convert_currency(
            from_currency="USD",
            to_currency="EUR",
            amount=1000,
            include_fees=True
        )
        print(f"1000 USD = {conversion['data']['converted_amount']} EUR")
        print(f"Exchange rate: {conversion['data']['exchange_rate']}")
        print(f"Total fees: {conversion['data']['total_fees']} USD")
        
        # 7. Estimate a payout
        print("\n7. Estimating payout...")
        estimate = client.payouts.estimate_payout(
            amount=500,
            source_currency="USD",
            destination_currency="EUR",
            destination_country="DE",
            payout_method="bank_transfer"
        )
        print(f"Payout estimate:")
        print(f"  Amount to send: {estimate['data']['source_amount']} USD")
        print(f"  Recipient receives: {estimate['data']['destination_amount']} EUR")
        print(f"  Exchange rate: {estimate['data']['exchange_rate']}")
        print(f"  Total fees: {estimate['data']['total_fees']} USD")
        
        # 8. Get supported currencies
        print("\n8. Getting supported currencies...")
        currencies = client.spot_rates.get_supported_currencies(include_metadata=True)
        print(f"Total supported currencies: {len(currencies['data']['currencies'])}")
        print("Sample currencies:")
        for currency in currencies['data']['currencies'][:5]:
            print(f"  {currency['code']}: {currency['name']}")
        
        # 9. List customer's accounts
        print("\n9. Listing customer accounts...")
        accounts = client.accounts.list_accounts(customer_id=customer_id)
        print(f"Customer has {len(accounts['data']['accounts'])} account(s)")
        
        # 10. Upload a document (example)
        print("\n10. Document upload example...")
        print("Note: This would upload a real file in practice")
        # document = client.entity_documents.upload_document(
        #     entity_id=customer_id,
        #     document_type="passport",
        #     file_path="/path/to/passport.pdf",
        #     description="Customer passport copy"
        # )
        
        print("\n✅ All operations completed successfully!")
        
    except BuckzyAPIError as e:
        print(f"\n❌ Buckzy API Error: {e}")
        if hasattr(e, 'details') and e.details:
            print(f"Details: {e.details}")
    
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    
    finally:
        # Clean up - close the client session
        client.close()
        print("\n🔒 Client session closed")

if __name__ == "__main__":
    main() 