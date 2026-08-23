"""
SurakshaNet — Error Schemas
Consistent error responses. No raw internal errors are ever exposed to clients.
Ref: Phase 5 Step 5.6
"""

from typing import Optional
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Standard error response shape for all error types."""
    error: str = Field(
        ...,
        description="Machine-readable error code"
    )
    message: str = Field(
        ...,
        description="Human-readable error description (safe for client display)"
    )
    request_id: Optional[str] = Field(
        default=None,
        description="Request ID if available at time of error"
    )


class ValidationError(Exception):
    """Raised when request validation fails."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class UpstreamServiceError(Exception):
    """Raised when an external AI service call fails."""
    def __init__(self, service: str, message: str):
        self.service = service
        self.message = message
        super().__init__(f"{service}: {self.message}")


class RateLimitError(Exception):
    """Raised when a session exceeds the rate limit."""
    def __init__(self, message: str = "Too many requests. Please wait before trying again."):
        self.message = message
        super().__init__(self.message)


class NotFoundError(Exception):
    """Raised when a requested resource does not exist."""
    def __init__(self, message: str = "The requested resource was not found."):
        self.message = message
        super().__init__(self.message)
