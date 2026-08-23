"""
SurakshaNet — Request Schemas
Validates every incoming API request against strict schema rules.
Ref: PLANNING.md Section 1.13, Phase 5 Step 5.3
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, validator


class ContentType(str, Enum):
    """Six supported content types for analysis."""
    TEXT = "text"
    URL = "url"
    SCREENSHOT = "screenshot"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"


class LanguageHint(str, Enum):
    """Supported language hints. 'auto' triggers automatic detection."""
    AUTO = "auto"
    ENGLISH = "en"
    HINDI = "hi"
    TAMIL = "ta"
    TELUGU = "te"


class AnalyzeRequest(BaseModel):
    """
    Request schema for POST /v1/analyze.
    Accepts content for scam/deepfake analysis.
    """
    content_type: ContentType = Field(
        ...,
        description="Type of content being submitted for analysis"
    )
    payload: str = Field(
        ...,
        min_length=1,
        max_length=50_000_000,  # ~50MB base64 for video
        description="Content to analyze: plain text, URL, or base64-encoded media"
    )
    language_hint: LanguageHint = Field(
        default=LanguageHint.AUTO,
        description="Language hint for analysis. Defaults to automatic detection."
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Anonymous session token. Created automatically if not provided."
    )

    @validator("payload")
    def payload_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Payload cannot be empty or whitespace-only")
        return v


class ReportRequest(BaseModel):
    """
    Request schema for POST /v1/report.
    Requires explicit dual consent before any data is recorded.
    Ref: PLANNING.md Section 1.8 (Advisory-Only Constraint)
    """
    request_id: str = Field(
        ...,
        description="The analysis request ID being reported"
    )
    session_id: str = Field(
        ...,
        description="Must match the session that submitted the original analysis"
    )
    user_confirmed_scam: bool = Field(
        ...,
        description="User explicitly confirms this content is a scam"
    )
    consent_share_with_cybercrime_cell: bool = Field(
        ...,
        description="User explicitly consents to share anonymized data with authorities"
    )

    @validator("user_confirmed_scam")
    def must_confirm_scam(cls, v):
        if not v:
            raise ValueError(
                "user_confirmed_scam must be true to submit a report. "
                "This is required by our advisory-only design constraint."
            )
        return v

    @validator("consent_share_with_cybercrime_cell")
    def must_consent_share(cls, v):
        if not v:
            raise ValueError(
                "consent_share_with_cybercrime_cell must be true to submit a report. "
                "Both confirmation and consent are required."
            )
        return v


class StatusRequest(BaseModel):
    """Query parameters for GET /v1/status/{request_id}."""
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID to verify ownership of the request"
    )
