"""
Main client for Buckzy API SDK
"""

import time
from typing import Optional, Dict, Any, Union
import requests
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

from .config import BuckzyConfig
from .auth import BuckzyAuth
from .exceptions import handle_error_response, BuckzyAPIError
from .endpoints.entity_documents import EntityDocumentsAPI
from .endpoints.customers import CustomersAPI
from .endpoints.spot_rates import SpotRatesAPI
from .endpoints.accounts import AccountsAPI
from .endpoints.payouts import PayoutsAPI


class BuckzyClient:
    """
    Main client for interacting with Buckzy API
    
    This client provides access to all Buckzy API endpoints:
    - Entity Documents Management
    - Customer Management (Individual & Corporate)
    - SPOT Rates
    - Account Management
    - Payout Transactions
    """
    
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        api_key: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        creditor_reference_id: Optional[str] = None,
        creditor_account_reference_id: Optional[str] = None,
        sandbox: bool = True,
        timeout: int = BuckzyConfig.DEFAULT_TIMEOUT,
        max_retries: int = BuckzyConfig.MAX_RETRIES,
        retry_backoff_factor: float = BuckzyConfig.RETRY_BACKOFF_FACTOR
    ):
        """
        Initialize Buckzy API client
        
        Args:
            client_id: OAuth2 client ID
            client_secret: OAuth2 client secret
            api_key: API key for requests
            username: Username for authentication
            password: Password for authentication
            creditor_reference_id: Creditor reference ID
            creditor_account_reference_id: Creditor account reference ID
            sandbox: Whether to use sandbox environment (default: True)
            timeout: Request timeout in seconds
            max_retries: Maximum number of retries for failed requests
            retry_backoff_factor: Backoff factor for retries
        """
        # Configuration
        self.sandbox = sandbox
        self.base_url = BuckzyConfig.get_base_url(sandbox)
        self.timeout = timeout
        self.creditor_reference_id = creditor_reference_id
        self.creditor_account_reference_id = creditor_account_reference_id
        
        # Authentication
        self.auth = BuckzyAuth(
            client_id=client_id,
            client_secret=client_secret,
            api_key=api_key,
            username=username,
            password=password,
            sandbox=sandbox
        )
        
        # Setup HTTP session with retries
        self.session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=retry_backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Initialize API endpoints
        self.entity_documents = EntityDocumentsAPI(self)
        self.customers = CustomersAPI(self)
        self.spot_rates = SpotRatesAPI(self)
        self.accounts = AccountsAPI(self)
        self.payouts = PayoutsAPI(self)
    
    @classmethod
    def from_env(cls) -> 'BuckzyClient':
        """
        Create client from environment variables
        
        Expected environment variables:
        - BUCKZY_CLIENT_ID
        - BUCKZY_CLIENT_SECRET
        - BUCKZY_API_KEY (optional)
        - BUCKZY_USERNAME (optional)
        - BUCKZY_PASSWORD (optional)
        - BUCKZY_CREDITOR_REFERENCE_ID (optional)
        - BUCKZY_CREDITOR_ACCOUNT_REFERENCE_ID (optional)
        - BUCKZY_SANDBOX (optional, default: true)
        
        Returns:
            Configured BuckzyClient instance
        """
        config = BuckzyConfig.from_env()
        
        if not config.get("client_id") or not config.get("client_secret"):
            raise ValueError("BUCKZY_CLIENT_ID and BUCKZY_CLIENT_SECRET environment variables are required")
        
        return cls(**config)
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> requests.Response:
        """
        Make HTTP request to Buckzy API
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: API endpoint path
            params: Query parameters
            data: Form data
            json_data: JSON data
            files: Files to upload
            headers: Additional headers
            timeout: Request timeout
        
        Returns:
            Response object
        
        Raises:
            BuckzyAPIError: If request fails
        """
        url = self.base_url + endpoint
        
        # Prepare headers
        request_headers = self.auth.get_auth_headers()
        if headers:
            request_headers.update(headers)
        
        # Handle file uploads
        if files:
            # Remove Content-Type header for multipart uploads
            request_headers.pop("Content-Type", None)
        
        # Add creditor information to request if available
        if json_data and self.creditor_reference_id:
            json_data["creditor_reference_id"] = self.creditor_reference_id
        if json_data and self.creditor_account_reference_id:
            json_data["creditor_account_reference_id"] = self.creditor_account_reference_id
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=json_data,
                data=data,
                files=files,
                headers=request_headers,
                timeout=timeout or self.timeout
            )
            
            # Handle error responses
            if not response.ok:
                handle_error_response(response)
            
            return response
            
        except requests.exceptions.Timeout:
            raise BuckzyAPIError("Request timed out")
        except requests.exceptions.ConnectionError:
            raise BuckzyAPIError("Connection error occurred")
        except requests.exceptions.RequestException as e:
            raise BuckzyAPIError(f"Request failed: {str(e)}")
    
    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> Union[Dict[str, Any], list]:
        """
        Make GET request
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers
            timeout: Request timeout
        
        Returns:
            Response data
        """
        response = self._make_request("GET", endpoint, params=params, headers=headers, timeout=timeout)
        return response.json() if response.content else {}
    
    def post(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> Union[Dict[str, Any], list]:
        """
        Make POST request
        
        Args:
            endpoint: API endpoint path
            json_data: JSON data
            data: Form data
            files: Files to upload
            headers: Additional headers
            timeout: Request timeout
        
        Returns:
            Response data
        """
        response = self._make_request(
            "POST", endpoint, json_data=json_data, data=data, files=files, headers=headers, timeout=timeout
        )
        return response.json() if response.content else {}
    
    def put(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> Union[Dict[str, Any], list]:
        """
        Make PUT request
        
        Args:
            endpoint: API endpoint path
            json_data: JSON data
            data: Form data
            headers: Additional headers
            timeout: Request timeout
        
        Returns:
            Response data
        """
        response = self._make_request("PUT", endpoint, json_data=json_data, data=data, headers=headers, timeout=timeout)
        return response.json() if response.content else {}
    
    def patch(
        self,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> Union[Dict[str, Any], list]:
        """
        Make PATCH request
        
        Args:
            endpoint: API endpoint path
            json_data: JSON data
            headers: Additional headers
            timeout: Request timeout
        
        Returns:
            Response data
        """
        response = self._make_request("PATCH", endpoint, json_data=json_data, headers=headers, timeout=timeout)
        return response.json() if response.content else {}
    
    def delete(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = None
    ) -> Union[Dict[str, Any], list]:
        """
        Make DELETE request
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            headers: Additional headers
            timeout: Request timeout
        
        Returns:
            Response data
        """
        response = self._make_request("DELETE", endpoint, params=params, headers=headers, timeout=timeout)
        return response.json() if response.content else {}
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check API health status
        
        Returns:
            Health status information
        """
        try:
            response = self.get("/health")
            return {
                "status": "healthy",
                "timestamp": time.time(),
                "response": response
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "timestamp": time.time(),
                "error": str(e)
            }
    
    def close(self) -> None:
        """Close the HTTP session"""
        if self.session:
            self.session.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close() 