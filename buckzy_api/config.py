"""
Configuration settings for Buckzy API SDK
"""

import os
from typing import Dict, Any

class BuckzyConfig:
    """Configuration class for Buckzy API"""
    
    # Base URLs
    SANDBOX_BASE_URL = "https://api-sandbox.buckzy.net"
    PRODUCTION_BASE_URL = "https://api.buckzy.net"
    AUTH_BASE_URL = "https://auth.buckzy.net"
    
    # API Endpoints
    ENDPOINTS = {
        # Authentication
        "auth": "/oauth/token",
        
        # Entity Documents Management
        "entity_documents": "/v1/entity/documents",
        "entity_document_upload": "/v1/entity/documents/upload",
        "entity_document_status": "/v1/entity/documents/{document_id}/status",
        "entity_document_download": "/v1/entity/documents/{document_id}/download",
        
        # Customer Management
        "customers": "/v1/customers",
        "customer_individual": "/v1/customers/individual",
        "customer_corporate": "/v1/customers/corporate",
        "customer_by_id": "/v1/customers/{customer_id}",
        "customer_documents": "/v1/customers/{customer_id}/documents",
        "customer_verification": "/v1/customers/{customer_id}/verification",
        "customer_onboarding": "/v1/customers/{customer_id}/onboarding",
        
        # SPOT Rates
        "spot_rates": "/v1/rates/spot",
        "rate_history": "/v1/rates/history",
        "supported_currencies": "/v1/rates/currencies",
        "rate_conversion": "/v1/rates/convert",
        
        # Account Management
        "accounts": "/v1/accounts",
        "account_balance": "/v1/accounts/{account_id}/balance",
        "account_transactions": "/v1/accounts/{account_id}/transactions",
        "account_statements": "/v1/accounts/{account_id}/statements",
        "virtual_accounts": "/v1/accounts/virtual",
        
        # Payout Transactions
        "payouts": "/v1/payouts",
        "payout_by_id": "/v1/payouts/{payout_id}",
        "payout_status": "/v1/payouts/{payout_id}/status",
        "payout_estimate": "/v1/payouts/estimate",
        "payout_batch": "/v1/payouts/batch",
        "payout_cancel": "/v1/payouts/{payout_id}/cancel",
    }
    
    # Request settings
    DEFAULT_TIMEOUT = 30
    MAX_RETRIES = 3
    RETRY_BACKOFF_FACTOR = 0.3
    
    # Supported file types for document upload
    SUPPORTED_FILE_TYPES = [
        "application/pdf",
        "image/jpeg",
        "image/png",
        "image/tiff",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ]
    
    # Maximum file size (in bytes) - 10MB
    MAX_FILE_SIZE = 10 * 1024 * 1024
    
    @classmethod
    def get_base_url(cls, sandbox: bool = True) -> str:
        """Get the appropriate base URL"""
        return cls.SANDBOX_BASE_URL if sandbox else cls.PRODUCTION_BASE_URL
    
    @classmethod
    def get_endpoint(cls, endpoint_name: str, **kwargs) -> str:
        """Get formatted endpoint URL"""
        endpoint = cls.ENDPOINTS.get(endpoint_name)
        if not endpoint:
            raise ValueError(f"Unknown endpoint: {endpoint_name}")
        
        return endpoint.format(**kwargs)
    
    @classmethod
    def from_env(cls) -> Dict[str, Any]:
        """Load configuration from environment variables"""
        return {
            "client_id": os.getenv("BUCKZY_CLIENT_ID"),
            "client_secret": os.getenv("BUCKZY_CLIENT_SECRET"),
            "api_key": os.getenv("BUCKZY_API_KEY"),
            "username": os.getenv("BUCKZY_USERNAME"),
            "password": os.getenv("BUCKZY_PASSWORD"),
            "creditor_reference_id": os.getenv("BUCKZY_CREDITOR_REFERENCE_ID"),
            "creditor_account_reference_id": os.getenv("BUCKZY_CREDITOR_ACCOUNT_REFERENCE_ID"),
            "sandbox": os.getenv("BUCKZY_SANDBOX", "true").lower() == "true"
        } 