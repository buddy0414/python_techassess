"""
Authentication module for Buckzy API SDK
"""

import time
from typing import Optional, Dict, Any
import requests
from .config import BuckzyConfig
from .exceptions import BuckzyAuthenticationError, handle_error_response


class BuckzyAuth:
    """Handles authentication for Buckzy API"""
    
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        api_key: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        sandbox: bool = True
    ):
        """
        Initialize authentication
        
        Args:
            client_id: OAuth2 client ID
            client_secret: OAuth2 client secret
            api_key: API key for requests
            username: Username for authentication
            password: Password for authentication
            sandbox: Whether to use sandbox environment
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.api_key = api_key
        self.username = username
        self.password = password
        self.sandbox = sandbox
        
        self._access_token: Optional[str] = None
        self._token_expires_at: Optional[float] = None
        self._refresh_token: Optional[str] = None
    
    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authentication headers for API requests
        
        Returns:
            Dictionary of authentication headers
        """
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # Add API key if available
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        
        # Add OAuth2 bearer token if available
        access_token = self.get_access_token()
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        
        return headers
    
    def get_access_token(self) -> Optional[str]:
        """
        Get valid access token, refreshing if necessary
        
        Returns:
            Valid access token or None
        """
        if self._is_token_expired():
            self._refresh_access_token()
        
        return self._access_token
    
    def _is_token_expired(self) -> bool:
        """Check if current token is expired"""
        if not self._access_token or not self._token_expires_at:
            return True
        
        # Add 60 seconds buffer to avoid edge cases
        return time.time() >= (self._token_expires_at - 60)
    
    def _refresh_access_token(self) -> None:
        """Refresh the access token"""
        try:
            if self._refresh_token:
                self._request_token_refresh()
            else:
                self._request_new_token()
        except Exception as e:
            raise BuckzyAuthenticationError(f"Failed to refresh access token: {str(e)}")
    
    def _request_new_token(self) -> None:
        """Request a new access token"""
        auth_url = BuckzyConfig.AUTH_BASE_URL + BuckzyConfig.get_endpoint("auth")
        
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        # Add username/password if available
        if self.username and self.password:
            data.update({
                "grant_type": "password",
                "username": self.username,
                "password": self.password
            })
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json"
        }
        
        response = requests.post(
            auth_url,
            data=data,
            headers=headers,
            timeout=BuckzyConfig.DEFAULT_TIMEOUT
        )
        
        if not response.ok:
            handle_error_response(response)
        
        token_data = response.json()
        self._process_token_response(token_data)
    
    def _request_token_refresh(self) -> None:
        """Refresh token using refresh token"""
        auth_url = BuckzyConfig.AUTH_BASE_URL + BuckzyConfig.get_endpoint("auth")
        
        data = {
            "grant_type": "refresh_token",
            "refresh_token": self._refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret
        }
        
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json"
        }
        
        response = requests.post(
            auth_url,
            data=data,
            headers=headers,
            timeout=BuckzyConfig.DEFAULT_TIMEOUT
        )
        
        if not response.ok:
            # If refresh fails, try to get a new token
            self._request_new_token()
            return
        
        token_data = response.json()
        self._process_token_response(token_data)
    
    def _process_token_response(self, token_data: Dict[str, Any]) -> None:
        """Process token response and store token information"""
        self._access_token = token_data.get("access_token")
        expires_in = token_data.get("expires_in", 3600)  # Default 1 hour
        self._token_expires_at = time.time() + expires_in
        self._refresh_token = token_data.get("refresh_token")
        
        if not self._access_token:
            raise BuckzyAuthenticationError("No access token received from authentication server")
    
    def revoke_token(self) -> None:
        """Revoke the current access token"""
        self._access_token = None
        self._token_expires_at = None
        self._refresh_token = None 