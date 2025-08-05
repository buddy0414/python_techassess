"""
Buckzy API Python SDK

A comprehensive Python SDK for the Buckzy Payment API, providing access to:
- Entity Documents Management
- Customer Management (Individual & Corporate)
- SPOT Rates
- Account Management
- Payout Transactions

Author: Buckzy API Python SDK
Version: 1.0.0
"""

from .client import BuckzyClient
from .exceptions import (
    BuckzyAPIError,
    BuckzyAuthenticationError,
    BuckzyValidationError,
    BuckzyRateLimitError,
    BuckzyServerError
)

__version__ = "1.0.0"
__all__ = [
    "BuckzyClient",
    "BuckzyAPIError",
    "BuckzyAuthenticationError", 
    "BuckzyValidationError",
    "BuckzyRateLimitError",
    "BuckzyServerError"
] 