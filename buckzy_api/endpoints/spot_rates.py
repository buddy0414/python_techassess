"""
SPOT Rates API endpoints for currency exchange rates and conversions
"""

from typing import Dict, Any, List, Optional, Union
from datetime import datetime, date, timedelta
from decimal import Decimal
from ..config import BuckzyConfig
from ..exceptions import BuckzyValidationError


class SpotRatesAPI:
    """API for managing SPOT currency exchange rates"""
    
    def __init__(self, client):
        """
        Initialize SPOT Rates API
        
        Args:
            client: BuckzyClient instance
        """
        self.client = client
    
    def get_spot_rates(
        self,
        base_currency: Optional[str] = None,
        target_currencies: Optional[List[str]] = None,
        include_metadata: bool = False
    ) -> Dict[str, Any]:
        """
        Get current spot exchange rates
        
        Args:
            base_currency: Base currency code (ISO 4217, e.g., 'USD')
            target_currencies: List of target currency codes
            include_metadata: Include rate metadata (timestamps, sources)
        
        Returns:
            Current spot rates
        """
        params = {}
        
        if base_currency:
            self._validate_currency_code(base_currency)
            params["base_currency"] = base_currency
        
        if target_currencies:
            for currency in target_currencies:
                self._validate_currency_code(currency)
            params["target_currencies"] = ",".join(target_currencies)
        
        if include_metadata:
            params["include_metadata"] = "true"
        
        endpoint = BuckzyConfig.get_endpoint("spot_rates")
        return self.client.get(endpoint, params=params)
    
    def get_currency_pair_rate(
        self,
        from_currency: str,
        to_currency: str,
        amount: Optional[Union[float, Decimal, str]] = None
    ) -> Dict[str, Any]:
        """
        Get exchange rate for a specific currency pair
        
        Args:
            from_currency: Source currency code
            to_currency: Target currency code
            amount: Amount to convert (optional)
        
        Returns:
            Exchange rate and converted amount if provided
        """
        self._validate_currency_code(from_currency)
        self._validate_currency_code(to_currency)
        
        params = {
            "from": from_currency,
            "to": to_currency
        }
        
        if amount is not None:
            if isinstance(amount, (int, float, Decimal)):
                if amount <= 0:
                    raise BuckzyValidationError("Amount must be greater than 0")
                params["amount"] = str(amount)
            else:
                try:
                    amount_decimal = Decimal(str(amount))
                    if amount_decimal <= 0:
                        raise BuckzyValidationError("Amount must be greater than 0")
                    params["amount"] = str(amount_decimal)
                except (ValueError, TypeError):
                    raise BuckzyValidationError("Invalid amount format")
        
        endpoint = BuckzyConfig.get_endpoint("spot_rates")
        return self.client.get(endpoint, params=params)
    
    def convert_currency(
        self,
        from_currency: str,
        to_currency: str,
        amount: Union[float, Decimal, str],
        rate_type: str = "spot",
        include_fees: bool = True
    ) -> Dict[str, Any]:
        """
        Convert currency using current rates
        
        Args:
            from_currency: Source currency code
            to_currency: Target currency code
            amount: Amount to convert
            rate_type: Type of rate to use ('spot', 'buy', 'sell')
            include_fees: Include conversion fees in calculation
        
        Returns:
            Conversion details with rate, fees, and final amount
        """
        self._validate_currency_code(from_currency)
        self._validate_currency_code(to_currency)
        
        if rate_type not in ['spot', 'buy', 'sell']:
            raise BuckzyValidationError("rate_type must be 'spot', 'buy', or 'sell'")
        
        # Validate amount
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        data = {
            "from_currency": from_currency,
            "to_currency": to_currency,
            "amount": str(amount_decimal),
            "rate_type": rate_type,
            "include_fees": include_fees
        }
        
        endpoint = BuckzyConfig.get_endpoint("rate_conversion")
        return self.client.post(endpoint, json_data=data)
    
    def get_rate_history(
        self,
        from_currency: str,
        to_currency: str,
        start_date: Optional[Union[str, datetime, date]] = None,
        end_date: Optional[Union[str, datetime, date]] = None,
        interval: str = "daily",
        limit: int = 100
    ) -> Dict[str, Any]:
        """
        Get historical exchange rates
        
        Args:
            from_currency: Source currency code
            to_currency: Target currency code
            start_date: Start date for history (defaults to 30 days ago)
            end_date: End date for history (defaults to today)
            interval: Data interval ('hourly', 'daily', 'weekly', 'monthly')
            limit: Maximum number of data points (max 1000)
        
        Returns:
            Historical rate data
        """
        self._validate_currency_code(from_currency)
        self._validate_currency_code(to_currency)
        
        if interval not in ['hourly', 'daily', 'weekly', 'monthly']:
            raise BuckzyValidationError("interval must be 'hourly', 'daily', 'weekly', or 'monthly'")
        
        params = {
            "from": from_currency,
            "to": to_currency,
            "interval": interval,
            "limit": min(limit, 1000)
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
        
        endpoint = BuckzyConfig.get_endpoint("rate_history")
        return self.client.get(endpoint, params=params)
    
    def get_supported_currencies(
        self,
        include_metadata: bool = False
    ) -> Dict[str, Any]:
        """
        Get list of supported currencies
        
        Args:
            include_metadata: Include currency metadata (names, symbols, decimals)
        
        Returns:
            List of supported currencies
        """
        params = {}
        if include_metadata:
            params["include_metadata"] = "true"
        
        endpoint = BuckzyConfig.get_endpoint("supported_currencies")
        return self.client.get(endpoint, params=params)
    
    def get_cross_rates(
        self,
        base_currency: str,
        target_currencies: List[str],
        rate_type: str = "spot"
    ) -> Dict[str, Any]:
        """
        Get cross rates for multiple currency pairs
        
        Args:
            base_currency: Base currency code
            target_currencies: List of target currency codes
            rate_type: Type of rate ('spot', 'buy', 'sell')
        
        Returns:
            Cross rates matrix
        """
        self._validate_currency_code(base_currency)
        
        if not target_currencies:
            raise BuckzyValidationError("At least one target currency must be provided")
        
        for currency in target_currencies:
            self._validate_currency_code(currency)
        
        if rate_type not in ['spot', 'buy', 'sell']:
            raise BuckzyValidationError("rate_type must be 'spot', 'buy', or 'sell'")
        
        params = {
            "base": base_currency,
            "targets": ",".join(target_currencies),
            "rate_type": rate_type
        }
        
        endpoint = BuckzyConfig.get_endpoint("spot_rates")
        return self.client.get(endpoint, params=params)
    
    def calculate_conversion_fees(
        self,
        from_currency: str,
        to_currency: str,
        amount: Union[float, Decimal, str],
        customer_tier: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Calculate conversion fees for a currency exchange
        
        Args:
            from_currency: Source currency code
            to_currency: Target currency code
            amount: Amount to convert
            customer_tier: Customer tier for fee calculation
        
        Returns:
            Fee breakdown and total cost
        """
        self._validate_currency_code(from_currency)
        self._validate_currency_code(to_currency)
        
        try:
            amount_decimal = Decimal(str(amount))
            if amount_decimal <= 0:
                raise BuckzyValidationError("Amount must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid amount format")
        
        data = {
            "from_currency": from_currency,
            "to_currency": to_currency,
            "amount": str(amount_decimal)
        }
        
        if customer_tier:
            data["customer_tier"] = customer_tier
        
        endpoint = BuckzyConfig.get_endpoint("rate_conversion") + "/fees"
        return self.client.post(endpoint, json_data=data)
    
    def get_rate_alerts(self) -> Dict[str, Any]:
        """
        Get configured rate alerts
        
        Returns:
            List of rate alerts
        """
        endpoint = BuckzyConfig.get_endpoint("spot_rates") + "/alerts"
        return self.client.get(endpoint)
    
    def create_rate_alert(
        self,
        from_currency: str,
        to_currency: str,
        target_rate: Union[float, Decimal, str],
        condition: str,
        notification_method: str = "email",
        expiry_date: Optional[Union[str, datetime, date]] = None
    ) -> Dict[str, Any]:
        """
        Create a rate alert
        
        Args:
            from_currency: Source currency code
            to_currency: Target currency code
            target_rate: Target exchange rate
            condition: Alert condition ('above', 'below', 'equals')
            notification_method: How to send notifications ('email', 'sms', 'webhook')
            expiry_date: When the alert expires
        
        Returns:
            Created alert information
        """
        self._validate_currency_code(from_currency)
        self._validate_currency_code(to_currency)
        
        if condition not in ['above', 'below', 'equals']:
            raise BuckzyValidationError("condition must be 'above', 'below', or 'equals'")
        
        if notification_method not in ['email', 'sms', 'webhook']:
            raise BuckzyValidationError("notification_method must be 'email', 'sms', or 'webhook'")
        
        try:
            rate_decimal = Decimal(str(target_rate))
            if rate_decimal <= 0:
                raise BuckzyValidationError("Target rate must be greater than 0")
        except (ValueError, TypeError):
            raise BuckzyValidationError("Invalid target rate format")
        
        data = {
            "from_currency": from_currency,
            "to_currency": to_currency,
            "target_rate": str(rate_decimal),
            "condition": condition,
            "notification_method": notification_method
        }
        
        if expiry_date:
            data["expiry_date"] = self._format_date(expiry_date)
        
        endpoint = BuckzyConfig.get_endpoint("spot_rates") + "/alerts"
        return self.client.post(endpoint, json_data=data)
    
    def delete_rate_alert(self, alert_id: str) -> Dict[str, Any]:
        """
        Delete a rate alert
        
        Args:
            alert_id: Alert ID to delete
        
        Returns:
            Deletion confirmation
        """
        endpoint = BuckzyConfig.get_endpoint("spot_rates") + f"/alerts/{alert_id}"
        return self.client.delete(endpoint)
    
    def get_market_status(self) -> Dict[str, Any]:
        """
        Get forex market status and trading hours
        
        Returns:
            Market status information
        """
        endpoint = BuckzyConfig.get_endpoint("spot_rates") + "/market-status"
        return self.client.get(endpoint)
    
    def get_volatility_data(
        self,
        currency_pairs: List[str],
        period: str = "24h"
    ) -> Dict[str, Any]:
        """
        Get volatility data for currency pairs
        
        Args:
            currency_pairs: List of currency pairs (e.g., ['USD/EUR', 'GBP/USD'])
            period: Time period for volatility ('1h', '24h', '7d', '30d')
        
        Returns:
            Volatility metrics
        """
        if not currency_pairs:
            raise BuckzyValidationError("At least one currency pair must be provided")
        
        if period not in ['1h', '24h', '7d', '30d']:
            raise BuckzyValidationError("period must be '1h', '24h', '7d', or '30d'")
        
        # Validate currency pair format
        for pair in currency_pairs:
            if '/' not in pair or len(pair.split('/')) != 2:
                raise BuckzyValidationError(f"Invalid currency pair format: {pair}")
            from_currency, to_currency = pair.split('/')
            self._validate_currency_code(from_currency)
            self._validate_currency_code(to_currency)
        
        params = {
            "pairs": ",".join(currency_pairs),
            "period": period
        }
        
        endpoint = BuckzyConfig.get_endpoint("spot_rates") + "/volatility"
        return self.client.get(endpoint, params=params)
    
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