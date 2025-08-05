#!/usr/bin/env python3
"""
Corporate Customer Management Example

This example demonstrates how to create and manage corporate customers
using the Buckzy API SDK.
"""

from datetime import date
from buckzy_api import BuckzyClient
from buckzy_api.exceptions import BuckzyAPIError

def main():
    """Corporate customer management example"""
    
    # Initialize client
    client = BuckzyClient.from_env()
    
    try:
        print("Creating a corporate customer...")
        
        # Corporate customer data
        corporate_data = {
            "company_name": "Tech Solutions Inc",
            "legal_name": "Tech Solutions Incorporated",
            "registration_number": "123456789",
            "registration_country": "US",
            "incorporation_date": date(2020, 3, 15),
            "business_type": "corporation",
            "industry": "technology",
            "email": "finance@techsolutions.com",
            "phone": "+1-555-0123",
            "website": "https://techsolutions.com",
            "address": {
                "street1": "456 Business Ave",
                "street2": "Suite 100",
                "city": "San Francisco",
                "state": "CA",
                "postal_code": "94102",
                "country": "US"
            },
            "authorized_representatives": [
                {
                    "first_name": "Jane",
                    "last_name": "Smith",
                    "email": "jane.smith@techsolutions.com",
                    "phone": "+1-555-0124",
                    "title": "Chief Financial Officer",
                    "authority_level": "full"
                },
                {
                    "first_name": "Bob",
                    "last_name": "Johnson",
                    "email": "bob.johnson@techsolutions.com",
                    "phone": "+1-555-0125",
                    "title": "Controller",
                    "authority_level": "limited"
                }
            ],
            "beneficial_owners": [
                {
                    "first_name": "Alice",
                    "last_name": "Wilson",
                    "nationality": "US",
                    "ownership_percentage": 65.0,
                    "date_of_birth": date(1975, 8, 20)
                },
                {
                    "first_name": "Charlie",
                    "last_name": "Brown",
                    "nationality": "US",
                    "ownership_percentage": 35.0,
                    "date_of_birth": date(1980, 12, 10)
                }
            ]
        }
        
        # Create corporate customer
        customer = client.customers.create_corporate_customer(**corporate_data)
        customer_id = customer["data"]["customer_id"]
        print(f"✓ Created corporate customer: {customer_id}")
        
        # Create business accounts
        print("\nCreating business accounts...")
        
        # USD Operating Account
        usd_account = client.accounts.create_account(
            customer_id=customer_id,
            account_type="business",
            currency="USD",
            account_name="USD Operating Account",
            description="Main USD operating account"
        )
        usd_account_id = usd_account["data"]["account_id"]
        print(f"✓ Created USD account: {usd_account_id}")
        
        # EUR Business Account
        eur_account = client.accounts.create_account(
            customer_id=customer_id,
            account_type="business",
            currency="EUR",
            account_name="EUR Business Account",
            description="European operations account"
        )
        eur_account_id = eur_account["data"]["account_id"]
        print(f"✓ Created EUR account: {eur_account_id}")
        
        # Virtual account for collections
        print("\nCreating virtual account for collections...")
        virtual_account = client.accounts.create_virtual_account(
            customer_id=customer_id,
            currency="USD",
            account_name="USD Collections Account",
            country="US",
            description="Virtual account for USD collections"
        )
        virtual_account_id = virtual_account["data"]["account_id"]
        print(f"✓ Created virtual account: {virtual_account_id}")
        
        # Start customer verification
        print("\nStarting customer verification...")
        verification = client.customers.verify_customer(
            customer_id=customer_id,
            verification_type="business",
            verification_data={
                "business_documents": ["certificate_of_incorporation", "articles_of_association"],
                "verification_level": "enhanced"
            }
        )
        print(f"✓ Started verification: {verification['data']['verification_id']}")
        
        # Check verification status
        verification_status = client.customers.get_verification_status(customer_id)
        print(f"Verification status: {verification_status['data']['status']}")
        
        # Create a sample international payout
        print("\nCreating international payout...")
        
        beneficiary = {
            "type": "business",
            "name": "European Supplier Ltd",
            "email": "payments@europeansupplier.com",
            "address": {
                "street1": "789 Supplier Street",
                "city": "Berlin",
                "postal_code": "10115",
                "country": "DE"
            },
            "bank_details": {
                "account_number": "DE89370400440532013000",
                "bank_name": "Deutsche Bank AG",
                "bank_address": "Berlin, Germany",
                "swift_code": "DEUTDEFF"
            },
            "business_registration": {
                "registration_number": "HRB123456",
                "registration_country": "DE"
            }
        }
        
        # Estimate the payout first
        estimate = client.payouts.estimate_payout(
            amount=10000,
            source_currency="USD",
            destination_currency="EUR",
            destination_country="DE",
            payout_method="bank_transfer"
        )
        print(f"Payout estimate: {estimate['data']['destination_amount']} EUR")
        
        # Create the payout
        payout = client.payouts.create_payout(
            source_account_id=usd_account_id,
            amount=10000,
            source_currency="USD",
            destination_currency="EUR",
            beneficiary=beneficiary,
            purpose_of_payment="Payment for services",
            reference="INV-2024-001",
            description="Monthly supplier payment"
        )
        payout_id = payout["data"]["payout_id"]
        print(f"✓ Created payout: {payout_id}")
        
        # Track payout status
        payout_status = client.payouts.get_payout_status(payout_id)
        print(f"Payout status: {payout_status['data']['status']}")
        
        # Get account balances
        print("\nAccount balances:")
        for account_id, currency in [(usd_account_id, "USD"), (eur_account_id, "EUR")]:
            balance = client.accounts.get_account_balance(account_id)
            print(f"  {currency}: {balance['data']['available_balance']} {balance['data']['currency']}")
        
        print("\n✅ Corporate customer setup completed successfully!")
        
    except BuckzyAPIError as e:
        print(f"\n❌ API Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main() 