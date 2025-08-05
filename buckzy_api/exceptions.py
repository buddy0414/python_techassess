"""
Custom exceptions for Buckzy API SDK
"""

from typing import Optional, Dict, Any


class BuckzyAPIError(Exception):
    """Base exception for all Buckzy API errors"""
    
    def __init__(
        self, 
        message: str, 
        status_code: Optional[int] = None,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
    
    def __str__(self) -> str:
        error_parts = [self.message]
        if self.status_code:
            error_parts.append(f"Status Code: {self.status_code}")
        if self.error_code:
            error_parts.append(f"Error Code: {self.error_code}")
        return " | ".join(error_parts)


class BuckzyAuthenticationError(BuckzyAPIError):
    """Raised when authentication fails"""
    pass


class BuckzyValidationError(BuckzyAPIError):
    """Raised when request validation fails"""
    pass


class BuckzyRateLimitError(BuckzyAPIError):
    """Raised when rate limit is exceeded"""
    
    def __init__(self, message: str, retry_after: Optional[int] = None, **kwargs):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class BuckzyServerError(BuckzyAPIError):
    """Raised when server returns 5xx errors"""
    pass


class BuckzyNotFoundError(BuckzyAPIError):
    """Raised when resource is not found"""
    pass


class BuckzyConflictError(BuckzyAPIError):
    """Raised when there's a conflict (409)"""
    pass


class BuckzyForbiddenError(BuckzyAPIError):
    """Raised when access is forbidden (403)"""
    pass


class BuckzyBadRequestError(BuckzyAPIError):
    """Raised when request is malformed (400)"""
    pass


def handle_error_response(response) -> None:
    """
    Handle HTTP error responses and raise appropriate exceptions
    
    Args:
        response: The HTTP response object
    
    Raises:
        BuckzyAPIError: Appropriate exception based on status code
    """
    status_code = response.status_code
    
    try:
        error_data = response.json()
        message = error_data.get("message", error_data.get("error", "Unknown error occurred"))
        error_code = error_data.get("error_code", error_data.get("code"))
        details = error_data.get("details", {})
    except (ValueError, KeyError):
        message = f"HTTP {status_code} error occurred"
        error_code = None
        details = {}
    
    if status_code == 400:
        raise BuckzyBadRequestError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    elif status_code == 401:
        raise BuckzyAuthenticationError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    elif status_code == 403:
        raise BuckzyForbiddenError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    elif status_code == 404:
        raise BuckzyNotFoundError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    elif status_code == 409:
        raise BuckzyConflictError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    elif status_code == 422:
        raise BuckzyValidationError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    elif status_code == 429:
        retry_after = response.headers.get("Retry-After")
        retry_after_int = int(retry_after) if retry_after and retry_after.isdigit() else None
        raise BuckzyRateLimitError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details,
            retry_after=retry_after_int
        )
    elif 500 <= status_code < 600:
        raise BuckzyServerError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        )
    else:
        raise BuckzyAPIError(
            message=message,
            status_code=status_code,
            error_code=error_code,
            details=details
        ) 