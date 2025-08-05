"""
Account Management API endpoints for managing Buckzy accounts
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date, timedelta
from decimal import Decimal
from ..config import BuckzyConfig
from ..exceptions import BuckzyValidationError


class AccountsAPI:
    """API for managing Buckzy accounts and balances"""
    
    def __init__(self, client):
        """
        Initialize Accounts API
        
        Args:
            client: BuckzyClient instance
        """
        self.client = client
    
    def list_accounts(
        self,
        customer_id: Optional[str] = None,
        account_type: Optional[str] = None,
        currency: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List accounts with optional filters
        
        Args:
            customer_id: Filter by customer ID
            account_type: Filter by account type ('business', 'personal', 'virtual')
            currency: Filter by currency code
            status: Filter by status ('active', 'inactive', 'suspended', 'closed')
            limit: Number of accounts to return (max 100)
            offset: Number of accounts to skip
        
        Returns:
            List of accounts
        """
        params = {
            "limit": min(limit, 100),
            "offset": offset
        }
        
        if customer_id:
            params["customer_id"] = customer_id
        
        if account_type:
            if account_type not in ['business', 'personal', 'virtual']:
                raise BuckzyValidationError("account_type must be 'business', 'personal', or 'virtual'")
            params["account_type"] = account_type
        
        if currency:
            self._validate_currency_code(currency)
            params["currency"] = currency
        
        if status:
            if status not in ['active', 'inactive', 'suspended', 'closed']:
                raise BuckzyValidationError("status must be 'active', 'inactive', 'suspended', or 'closed'")
            params["status"] = status
        
        endpoint = BuckzyConfig.get_endpoint("accounts")
        return self.client.get(endpoint, params=params)
    
    def get_account(self, account_id: str) -> Dict[str, Any]:
        """
        Get account details by ID
        
        Args:
            account_id: Account ID
        
        Returns:
            Account details
        """
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "")
        return self.client.get(endpoint)
    
    def create_account(
        self,
        customer_id: str,
        account_type: str,
        currency: str,
        account_name: str,
        description: Optional[str] = None,
        reference_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new account
        
        Args:
            customer_id: Customer ID who owns the account
            account_type: Type of account ('business', 'personal', 'virtual')
            currency: Account currency (ISO 4217 code)
            account_name: Human-readable account name
            description: Account description
            reference_id: External reference ID
            metadata: Additional metadata
        
        Returns:
            Created account information
        """
        if account_type not in ['business', 'personal', 'virtual']:
            raise BuckzyValidationError("account_type must be 'business', 'personal', or 'virtual'")
        
        self._validate_currency_code(currency)
        
        data = {
            "customer_id": customer_id,
            "account_type": account_type,
            "currency": currency,
            "account_name": account_name
        }
        
        if description:
            data["description"] = description
        if reference_id:
            data["reference_id"] = reference_id
        if metadata:
            data["metadata"] = metadata
        
        endpoint = BuckzyConfig.get_endpoint("accounts")
        return self.client.post(endpoint, json_data=data)
    
    def create_virtual_account(
        self,
        customer_id: str,
        currency: str,
        account_name: str,
        country: str,
        bank_details: Optional[Dict[str, str]] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a virtual account for collecting payments
        
        Args:
            customer_id: Customer ID
            currency: Account currency
            account_name: Account name
            country: Country code for virtual account
            bank_details: Specific bank routing details
            description: Account description
            metadata: Additional metadata
        
        Returns:
            Created virtual account with bank details
        """
        self._validate_currency_code(currency)
        
        if len(country) != 2:
            raise BuckzyValidationError("Country code must be ISO 3166-1 alpha-2 format")
        
        data = {
            "customer_id": customer_id,
            "account_type": "virtual",
            "currency": currency,
            "account_name": account_name,
            "country": country
        }
        
        if bank_details:
            data["bank_details"] = bank_details
        if description:
            data["description"] = description
        if metadata:
            data["metadata"] = metadata
        
        endpoint = BuckzyConfig.get_endpoint("virtual_accounts")
        return self.client.post(endpoint, json_data=data)
    
    def get_account_balance(self, account_id: str) -> Dict[str, Any]:
        """
        Get current account balance
        
        Args:
            account_id: Account ID
        
        Returns:
            Current balance information
        """
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id)
        return self.client.get(endpoint)
    
    def get_account_balances(self, account_ids: List[str]) -> Dict[str, Any]:
        """
        Get balances for multiple accounts
        
        Args:
            account_ids: List of account IDs
        
        Returns:
            Balances for all requested accounts
        """
        if not account_ids:
            raise BuckzyValidationError("At least one account ID must be provided")
        
        if len(account_ids) > 50:
            raise BuckzyValidationError("Maximum 50 accounts allowed per request")
        
        params = {
            "account_ids": ",".join(account_ids)
        }
        
        endpoint = BuckzyConfig.get_endpoint("accounts") + "/balances"
        return self.client.get(endpoint, params=params)
    
    def get_account_transactions(
        self,
        account_id: str,
        start_date: Optional[Union[str, datetime, date]] = None,
        end_date: Optional[Union[str, datetime, date]] = None,
        transaction_type: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Get account transaction history
        
        Args:
            account_id: Account ID
            start_date: Start date for transactions
            end_date: End date for transactions
            transaction_type: Filter by type ('credit', 'debit', 'transfer')
            status: Filter by status ('pending', 'completed', 'failed', 'cancelled')
            limit: Number of transactions to return (max 200)
            offset: Number of transactions to skip
        
        Returns:
            Account transaction history
        """
        params = {
            "limit": min(limit, 200),
            "offset": offset
        }
        
        if start_date:
            params["start_date"] = self._format_date(start_date)
        else:
            # Default to 30 days ago
            default_start = datetime.now() - timedelta(days=30)
            params["start_date"] = default_start.strftime("%Y-%m-%d")
        
        if end_date:
            params["end_date"] = self._format_date(end_date)
        else:
            params["end_date"] = datetime.now().strftime("%Y-%m-%d")
        
        if transaction_type:
            if transaction_type not in ['credit', 'debit', 'transfer']:
                raise BuckzyValidationError("transaction_type must be 'credit', 'debit', or 'transfer'")
            params["transaction_type"] = transaction_type
        
        if status:
            if status not in ['pending', 'completed', 'failed', 'cancelled']:
                raise BuckzyValidationError("status must be 'pending', 'completed', 'failed', or 'cancelled'")
            params["status"] = status
        
        endpoint = BuckzyConfig.get_endpoint("account_transactions", account_id=account_id)
        return self.client.get(endpoint, params=params)
    
    def get_account_statements(
        self,
        account_id: str,
        start_date: Union[str, datetime, date],
        end_date: Union[str, datetime, date],
        format_type: str = "pdf"
    ) -> Dict[str, Any]:
        """
        Generate account statement
        
        Args:
            account_id: Account ID
            start_date: Statement start date
            end_date: Statement end date
            format_type: Statement format ('pdf', 'csv', 'excel')
        
        Returns:
            Statement generation response
        """
        if format_type not in ['pdf', 'csv', 'excel']:
            raise BuckzyValidationError("format_type must be 'pdf', 'csv', or 'excel'")
        
        data = {
            "start_date": self._format_date(start_date),
            "end_date": self._format_date(end_date),
            "format": format_type
        }
        
        endpoint = BuckzyConfig.get_endpoint("account_statements", account_id=account_id)
        return self.client.post(endpoint, json_data=data)
    
    def update_account(
        self,
        account_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update account information
        
        Args:
            account_id: Account ID
            updates: Dictionary containing fields to update
        
        Returns:
            Updated account information
        """
        if not updates:
            raise BuckzyValidationError("Updates dictionary cannot be empty")
        
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "")
        return self.client.put(endpoint, json_data=updates)
    
    def close_account(
        self,
        account_id: str,
        reason: Optional[str] = None,
        force_close: bool = False
    ) -> Dict[str, Any]:
        """
        Close an account
        
        Args:
            account_id: Account ID
            reason: Reason for closing
            force_close: Force close even with remaining balance
        
        Returns:
            Account closure confirmation
        """
        data = {
            "action": "close",
            "force_close": force_close
        }
        
        if reason:
            data["reason"] = reason
        
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "")
        return self.client.patch(endpoint, json_data=data)
    
    def suspend_account(
        self,
        account_id: str,
        reason: str
    ) -> Dict[str, Any]:
        """
        Suspend an account
        
        Args:
            account_id: Account ID
            reason: Reason for suspension
        
        Returns:
            Account suspension confirmation
        """
        data = {
            "action": "suspend",
            "reason": reason
        }
        
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "")
        return self.client.patch(endpoint, json_data=data)
    
    def reactivate_account(
        self,
        account_id: str,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Reactivate a suspended account
        
        Args:
            account_id: Account ID
            reason: Reason for reactivation
        
        Returns:
            Account reactivation confirmation
        """
        data = {
            "action": "reactivate"
        }
        
        if reason:
            data["reason"] = reason
        
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "")
        return self.client.patch(endpoint, json_data=data)
    
    def internal_transfer(
        self,
        from_account_id: str,
        to_account_id: str,
        amount: Union[float, Decimal, str],
        currency: str,
        reference: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Transfer funds between accounts
        
        Args:
            from_account_id: Source account ID
            to_account_id: Destination account ID
            amount: Transfer amount
            currency: Transfer currency
            reference: Transfer reference
            description: Transfer description
            metadata: Additional metadata
        
        Returns:
            Transfer confirmation
        """
        self._validate_currency_code(currency)
        
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        data = {
            "from_account_id": from_account_id,
            "to_account_id": to_account_id,
            "amount": str(amount_decimal),
            "currency": currency
        }
        
        if reference:
            data["reference"] = reference
        if description:
            data["description"] = description
        if metadata:
            data["metadata"] = metadata
        
        endpoint = BuckzyConfig.get_endpoint("accounts") + "/transfer"
        return self.client.post(endpoint, json_data=data)
    
    def get_account_limits(self, account_id: str) -> Dict[str, Any]:
        """
        Get account transaction limits
        
        Args:
            account_id: Account ID
        
        Returns:
            Account limits information
        """
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "/limits")
        return self.client.get(endpoint)
    
    def update_account_limits(
        self,
        account_id: str,
        limits: Dict[str, Union[float, Decimal, str]]
    ) -> Dict[str, Any]:
        """
        Update account transaction limits
        
        Args:
            account_id: Account ID
            limits: Dictionary of limits to update (e.g., daily_limit, monthly_limit)
        
        Returns:
            Updated limits confirmation
        """
        if not limits:
            raise BuckzyValidationError("Limits dictionary cannot be empty")
        
        # Validate limit amounts
        validated_limits = {}
        for limit_type, limit_value in limits.items():
            try:
                limit_decimal = Decimal(str(limit_value))
                if limit_decimal < 0:
                    raise BuckzyValidationError(f"Limit {limit_type} must be non-negative")
                validated_limits[limit_type] = str(limit_decimal)
            except (ValueError, TypeError):
                raise BuckzyValidationError(f"Invalid format for limit {limit_type}")
        
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "/limits")
        return self.client.put(endpoint, json_data=validated_limits)
    
    def get_account_fees(self, account_id: str) -> Dict[str, Any]:
        """
        Get account fee structure
        
        Args:
            account_id: Account ID
        
        Returns:
            Account fee information
        """
        endpoint = BuckzyConfig.get_endpoint("account_balance", account_id=account_id).replace("/balance", "/fees")
        return self.client.get(endpoint)
    
    def calculate_transfer_fee(
        self,
        from_account_id: str,
        to_account_id: str,
        amount: Union[float, Decimal, str],
        currency: str
    ) -> Dict[str, Any]:
        """
        Calculate fee for a transfer
        
        Args:
            from_account_id: Source account ID
            to_account_id: Destination account ID
            amount: Transfer amount
            currency: Transfer currency
        
        Returns:
            Fee calculation
        """
        self._validate_currency_code(currency)
        
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        data = {
            "from_account_id": from_account_id,
            "to_account_id": to_account_id,
            "amount": str(amount_decimal),
            "currency": currency
        }
        
        endpoint = BuckzyConfig.get_endpoint("accounts") + "/transfer/fee"
        return self.client.post(endpoint, json_data=data)
    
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