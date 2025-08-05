"""
Payout Transaction API endpoints for managing cross-border payments and payouts
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date, timedelta
from decimal import Decimal
from ..config import BuckzyConfig
from ..exceptions import BuckzyValidationError


class PayoutsAPI:
    """API for managing payout transactions"""
    
    def __init__(self, client):
        """
        Initialize Payouts API
        
        Args:
            client: BuckzyClient instance
        """
        self.client = client
    
    def list_payouts(
        self,
        status: Optional[str] = None,
        currency: Optional[str] = None,
        destination_country: Optional[str] = None,
        start_date: Optional[Union[str, datetime, date]] = None,
        end_date: Optional[Union[str, datetime, date]] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List payouts with optional filters
        
        Args:
            status: Filter by status ('pending', 'processing', 'completed', 'failed', 'cancelled')
            currency: Filter by currency code
            destination_country: Filter by destination country code
            start_date: Start date for payouts
            end_date: End date for payouts
            limit: Number of payouts to return (max 100)
            offset: Number of payouts to skip
        
        Returns:
            List of payouts
        """
        params = {
            "limit": min(limit, 100),
            "offset": offset
        }
        
        if status:
            valid_statuses = ['pending', 'processing', 'completed', 'failed', 'cancelled']
            if status not in valid_statuses:
                raise BuckzyValidationError(f"status must be one of: {', '.join(valid_statuses)}")
            params["status"] = status
        
        if currency:
            self._validate_currency_code(currency)
            params["currency"] = currency
        
        if destination_country:
            if len(destination_country) != 2:
                raise BuckzyValidationError("destination_country must be ISO 3166-1 alpha-2 format")
            params["destination_country"] = destination_country
        
        if start_date:
            params["start_date"] = self._format_date(start_date)
        
        if end_date:
            params["end_date"] = self._format_date(end_date)
        
        endpoint = BuckzyConfig.get_endpoint("payouts")
        return self.client.get(endpoint, params=params)
    
    def get_payout(self, payout_id: str) -> Dict[str, Any]:
        """
        Get payout details by ID
        
        Args:
            payout_id: Payout ID
        
        Returns:
            Payout details
        """
        endpoint = BuckzyConfig.get_endpoint("payout_by_id", payout_id=payout_id)
        return self.client.get(endpoint)
    
    def create_payout(
        self,
        source_account_id: str,
        amount: Union[float, Decimal, str],
        source_currency: str,
        destination_currency: str,
        beneficiary: Dict[str, Any],
        purpose_of_payment: str,
        reference: Optional[str] = None,
        description: Optional[str] = None,
        expected_settlement_date: Optional[Union[str, datetime, date]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new payout
        
        Args:
            source_account_id: Source account ID
            amount: Payout amount
            source_currency: Source currency code
            destination_currency: Destination currency code
            beneficiary: Beneficiary information dictionary containing:
                - type: 'individual' or 'business'
                - name: Beneficiary name
                - email: Email address (optional)
                - phone: Phone number (optional)
                - address: Address dictionary
                - bank_details: Bank account details
                - identification: ID documents (for individuals)
                - business_registration: Business details (for businesses)
            purpose_of_payment: Purpose/reason for the payment
            reference: Payment reference
            description: Payment description
            expected_settlement_date: When payment should settle
            metadata: Additional metadata
        
        Returns:
            Created payout information
        """
        self._validate_currency_code(source_currency)
        self._validate_currency_code(destination_currency)
        
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        # Validate beneficiary
        self._validate_beneficiary(beneficiary)
        
        data = {
            "source_account_id": source_account_id,
            "amount": str(amount_decimal),
            "source_currency": source_currency,
            "destination_currency": destination_currency,
            "beneficiary": beneficiary,
            "purpose_of_payment": purpose_of_payment
        }
        
        if reference:
            data["reference"] = reference
        if description:
            data["description"] = description
        if expected_settlement_date:
            data["expected_settlement_date"] = self._format_date(expected_settlement_date)
        if metadata:
            data["metadata"] = metadata
        
        endpoint = BuckzyConfig.get_endpoint("payouts")
        return self.client.post(endpoint, json_data=data)
    
    def create_batch_payout(
        self,
        payouts: List[Dict[str, Any]],
        batch_reference: Optional[str] = None,
        batch_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create multiple payouts in a single batch
        
        Args:
            payouts: List of payout dictionaries (same format as create_payout)
            batch_reference: Batch reference identifier
            batch_description: Batch description
        
        Returns:
            Batch payout creation response
        """
        if not payouts:
            raise BuckzyValidationError("At least one payout must be provided")
        
        if len(payouts) > 100:
            raise BuckzyValidationError("Maximum 100 payouts allowed per batch")
        
        # Validate each payout in the batch
        for i, payout in enumerate(payouts):
            required_fields = ['source_account_id', 'amount', 'source_currency', 'destination_currency', 'beneficiary', 'purpose_of_payment']
            for field in required_fields:
                if field not in payout:
                    raise BuckzyValidationError(f"Payout {i}: '{field}' is required")
            
            self._validate_currency_code(payout['source_currency'])
            self._validate_currency_code(payout['destination_currency'])
            self._validate_beneficiary(payout['beneficiary'])
        
        data = {
            "payouts": payouts
        }
        
        if batch_reference:
            data["batch_reference"] = batch_reference
        if batch_description:
            data["batch_description"] = batch_description
        
        endpoint = BuckzyConfig.get_endpoint("payout_batch")
        return self.client.post(endpoint, json_data=data)
    
    def estimate_payout(
        self,
        amount: Union[float, Decimal, str],
        source_currency: str,
        destination_currency: str,
        destination_country: str,
        payout_method: str = "bank_transfer"
    ) -> Dict[str, Any]:
        """
        Estimate payout costs and exchange rates
        
        Args:
            amount: Payout amount
            source_currency: Source currency code
            destination_currency: Destination currency code
            destination_country: Destination country code
            payout_method: Payout method ('bank_transfer', 'mobile_money', 'cash_pickup')
        
        Returns:
            Payout estimation with fees and exchange rates
        """
        self._validate_currency_code(source_currency)
        self._validate_currency_code(destination_currency)
        
        if len(destination_country) != 2:
            raise BuckzyValidationError("destination_country must be ISO 3166-1 alpha-2 format")
        
        valid_methods = ['bank_transfer', 'mobile_money', 'cash_pickup', 'digital_wallet']
        if payout_method not in valid_methods:
            raise BuckzyValidationError(f"payout_method must be one of: {', '.join(valid_methods)}")
        
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        data = {
            "amount": str(amount_decimal),
            "source_currency": source_currency,
            "destination_currency": destination_currency,
            "destination_country": destination_country,
            "payout_method": payout_method
        }
        
        endpoint = BuckzyConfig.get_endpoint("payout_estimate")
        return self.client.post(endpoint, json_data=data)
    
    def get_payout_status(self, payout_id: str) -> Dict[str, Any]:
        """
        Get detailed payout status
        
        Args:
            payout_id: Payout ID
        
        Returns:
            Detailed payout status information
        """
        endpoint = BuckzyConfig.get_endpoint("payout_status", payout_id=payout_id)
        return self.client.get(endpoint)
    
    def cancel_payout(self, payout_id: str, reason: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancel a pending payout
        
        Args:
            payout_id: Payout ID
            reason: Reason for cancellation
        
        Returns:
            Cancellation confirmation
        """
        data = {}
        if reason:
            data["reason"] = reason
        
        endpoint = BuckzyConfig.get_endpoint("payout_cancel", payout_id=payout_id)
        return self.client.post(endpoint, json_data=data)
    
    def update_payout(
        self,
        payout_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update payout information (only allowed for pending payouts)
        
        Args:
            payout_id: Payout ID
            updates: Dictionary containing fields to update
        
        Returns:
            Updated payout information
        """
        if not updates:
            raise BuckzyValidationError("Updates dictionary cannot be empty")
        
        endpoint = BuckzyConfig.get_endpoint("payout_by_id", payout_id=payout_id)
        return self.client.put(endpoint, json_data=updates)
    
    def get_payout_methods(self, country_code: str) -> Dict[str, Any]:
        """
        Get available payout methods for a country
        
        Args:
            country_code: ISO 3166-1 alpha-2 country code
        
        Returns:
            Available payout methods and requirements
        """
        if len(country_code) != 2:
            raise BuckzyValidationError("country_code must be ISO 3166-1 alpha-2 format")
        
        params = {"country": country_code}
        
        endpoint = BuckzyConfig.get_endpoint("payouts") + "/methods"
        return self.client.get(endpoint, params=params)
    
    def get_payout_requirements(
        self,
        country_code: str,
        payout_method: str,
        currency: str
    ) -> Dict[str, Any]:
        """
        Get requirements for a specific payout method
        
        Args:
            country_code: Destination country code
            payout_method: Payout method
            currency: Destination currency
        
        Returns:
            Required fields and validation rules
        """
        if len(country_code) != 2:
            raise BuckzyValidationError("country_code must be ISO 3166-1 alpha-2 format")
        
        self._validate_currency_code(currency)
        
        params = {
            "country": country_code,
            "method": payout_method,
            "currency": currency
        }
        
        endpoint = BuckzyConfig.get_endpoint("payouts") + "/requirements"
        return self.client.get(endpoint, params=params)
    
    def validate_beneficiary(
        self,
        beneficiary: Dict[str, Any],
        country_code: str,
        payout_method: str
    ) -> Dict[str, Any]:
        """
        Validate beneficiary information against requirements
        
        Args:
            beneficiary: Beneficiary information
            country_code: Destination country code
            payout_method: Payout method
        
        Returns:
            Validation results
        """
        if len(country_code) != 2:
            raise BuckzyValidationError("country_code must be ISO 3166-1 alpha-2 format")
        
        data = {
            "beneficiary": beneficiary,
            "country": country_code,
            "payout_method": payout_method
        }
        
        endpoint = BuckzyConfig.get_endpoint("payouts") + "/validate-beneficiary"
        return self.client.post(endpoint, json_data=data)
    
    def get_payout_receipt(self, payout_id: str, format_type: str = "pdf") -> bytes:
        """
        Download payout receipt
        
        Args:
            payout_id: Payout ID
            format_type: Receipt format ('pdf', 'html')
        
        Returns:
            Receipt content as bytes
        """
        if format_type not in ['pdf', 'html']:
            raise BuckzyValidationError("format_type must be 'pdf' or 'html'")
        
        params = {"format": format_type}
        
        endpoint = BuckzyConfig.get_endpoint("payout_by_id", payout_id=payout_id) + "/receipt"
        response = self.client._make_request("GET", endpoint, params=params)
        return response.content
    
    def track_payout(self, payout_id: str) -> Dict[str, Any]:
        """
        Get payout tracking information
        
        Args:
            payout_id: Payout ID
        
        Returns:
            Tracking information with status history
        """
        endpoint = BuckzyConfig.get_endpoint("payout_by_id", payout_id=payout_id) + "/tracking"
        return self.client.get(endpoint)
    
    def get_compliance_data(self, payout_id: str) -> Dict[str, Any]:
        """
        Get compliance and regulatory data for a payout
        
        Args:
            payout_id: Payout ID
        
        Returns:
            Compliance data and status
        """
        endpoint = BuckzyConfig.get_endpoint("payout_by_id", payout_id=payout_id) + "/compliance"
        return self.client.get(endpoint)
    
    def search_payouts(
        self,
        query: str,
        search_fields: Optional[List[str]] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Search payouts by various criteria
        
        Args:
            query: Search query
            search_fields: Fields to search in ('reference', 'beneficiary_name', 'description')
            limit: Maximum number of results
        
        Returns:
            Search results
        """
        params = {
            "q": query,
            "limit": min(limit, 100)
        }
        
        if search_fields:
            valid_fields = ['reference', 'beneficiary_name', 'description', 'payout_id']
            for field in search_fields:
                if field not in valid_fields:
                    raise BuckzyValidationError(f"Invalid search field: {field}")
            params["fields"] = ",".join(search_fields)
        
        endpoint = BuckzyConfig.get_endpoint("payouts")
        return self.client.get(endpoint, params=params)
    
    def get_exchange_rate_lock(
        self,
        source_currency: str,
        destination_currency: str,
        amount: Union[float, Decimal, str],
        lock_duration: int = 3600
    ) -> Dict[str, Any]:
        """
        Lock an exchange rate for a future payout
        
        Args:
            source_currency: Source currency code
            destination_currency: Destination currency code
            amount: Amount to lock rate for
            lock_duration: Lock duration in seconds (default: 1 hour)
        
        Returns:
            Rate lock information
        """
        self._validate_currency_code(source_currency)
        self._validate_currency_code(destination_currency)
        
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        if lock_duration < 300 or lock_duration > 86400:  # 5 minutes to 24 hours
            raise BuckzyValidationError("lock_duration must be between 300 and 86400 seconds")
        
        data = {
            "source_currency": source_currency,
            "destination_currency": destination_currency,
            "amount": str(amount_decimal),
            "lock_duration": lock_duration
        }
        
        endpoint = BuckzyConfig.get_endpoint("payouts") + "/rate-lock"
        return self.client.post(endpoint, json_data=data)
    
    def _validate_beneficiary(self, beneficiary: Dict[str, Any]) -> None:
        """
        Validate beneficiary information
        
        Args:
            beneficiary: Beneficiary dictionary
        
        Raises:
            BuckzyValidationError: If beneficiary data is invalid
        """
        required_fields = ['type', 'name']
        for field in required_fields:
            if field not in beneficiary:
                raise BuckzyValidationError(f"Beneficiary field '{field}' is required")
        
        if beneficiary['type'] not in ['individual', 'business']:
            raise BuckzyValidationError("Beneficiary type must be 'individual' or 'business'")
        
        # Validate address if provided
        if 'address' in beneficiary:
            address = beneficiary['address']
            if not isinstance(address, dict):
                raise BuckzyValidationError("Beneficiary address must be a dictionary")
            
            address_required = ['street1', 'city', 'country']
            for field in address_required:
                if field not in address:
                    raise BuckzyValidationError(f"Beneficiary address field '{field}' is required")
        
        # Validate bank details if provided
        if 'bank_details' in beneficiary:
            bank_details = beneficiary['bank_details']
            if not isinstance(bank_details, dict):
                raise BuckzyValidationError("Beneficiary bank_details must be a dictionary")
            
            if 'account_number' not in bank_details:
                raise BuckzyValidationError("Beneficiary bank_details must include 'account_number'")
    
    def _validate_currency_code(self, currency_code: str) -> None:
        """
        Validate currency code format
        
        Args:
            currency_code: Currency code to validate
        
        Raises:
            BuckzyValidationError: If currency code is invalid
        """
        if not currency_code or not isinstance(currency_code, str):
            raise BuckzyValidationError("Currency code must be a non-empty string")
        
        if len(currency_code) != 3:
            raise BuckzyValidationError("Currency code must be exactly 3 characters (ISO 4217)")
        
        if not currency_code.isupper():
            raise BuckzyValidationError("Currency code must be uppercase")
        
        if not currency_code.isalpha():
            raise BuckzyValidationError("Currency code must contain only letters")
    
    def _format_date(self, date_value: Union[str, datetime, date]) -> str:
        """
        Format date to ISO string format (YYYY-MM-DD)
        
        Args:
            date_value: Date in various formats
        
        Returns:
            Formatted date string
        """
        if isinstance(date_value, str):
            return date_value
        elif isinstance(date_value, datetime):
            return date_value.strftime("%Y-%m-%d")
        elif isinstance(date_value, date):
            return date_value.strftime("%Y-%m-%d")
        else:
            raise BuckzyValidationError("Date must be a string, datetime, or date object") 