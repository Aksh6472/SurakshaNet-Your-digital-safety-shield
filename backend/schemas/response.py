"""
SurakshaNet — Response Schemas
The standard response format shared by ALL pipelines.
Ref: PLANNING.md Section 1.3, Phase 5 Step 5.7
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RedFlag(BaseModel):
    """
    A single red-flag finding from any detection pipeline.
    Every red flag uses a code from the fixed code list in data/red_flag_codes.py.
    """
    code: str = Field(
        ...,
        description="Fixed red-flag code from the shared code registry"
    )
    explanation: str = Field(
        ...,
        description="Human-readable explanation in the user's language"
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Confidence value (0.0–1.0) for this specific flag"
    )
    detail: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional structured detail (e.g., suspicious_domain, legitimate_domain)"
    )


class AnalysisResponse(BaseModel):
    """
    The unified response schema returned by every analysis pipeline.
    Both synchronous (text/URL) and asynchronous (media) paths produce this exact shape.
    Ref: Phase 12 Step 12.7
    """
    request_id: str = Field(
        ...,
        description="Unique identifier for this analysis request"
    )
    risk_score: int = Field(
        ...,
        ge=0,
        le=100,
        description="Composite risk score from weighted ensemble (0–100)"
    )
    verdict: str = Field(
        ...,
        description="Risk classification: Low, Medium, High, or Critical"
    )
    red_flags: List[RedFlag] = Field(
        default_factory=list,
        description="Individual red-flag findings, ordered by confidence descending"
    )
    recommended_action: str = Field(
        ...,
        description="Action identifier from the recommendation mapping table"
    )
    action_text: str = Field(
        ...,
        description="Human-readable, localized action recommendation"
    )
    content_type: str = Field(
        ...,
        description="The content type that was analyzed"
    )
    language: str = Field(
        default="en",
        description="Language code used for the response localization"
    )
    is_partial: bool = Field(
        default=False,
        description="True if some analysis signals were unavailable (partial_degraded)"
    )
    report_option: str = Field(
        default="/v1/report",
        description="Endpoint for optional scam reporting"
    )
    timestamp: str = Field(
        ...,
        description="ISO 8601 UTC timestamp of result generation"
    )


class AsyncAcceptedResponse(BaseModel):
    """
    Response for asynchronous media submissions (202 Accepted).
    Client polls the status_url for the final result.
    """
    request_id: str
    status: str = "processing"
    status_url: str
    estimated_wait_seconds: int = 15
    message: str = "Your content is being analyzed. Check the status URL for results."


class StatusResponse(BaseModel):
    """
    Response for status polling (GET /v1/status/{request_id}).
    """
    request_id: str
    status: str = Field(
        ...,
        description="processing, complete, or partial_degraded"
    )
    stage: Optional[str] = Field(
        default=None,
        description="Current processing stage (for granular progress)"
    )
    progress_message: Optional[str] = Field(
        default=None,
        description="Human-readable progress update"
    )
    result: Optional[AnalysisResponse] = Field(
        default=None,
        description="Full analysis result (populated when status is complete)"
    )


class ReportResponse(BaseModel):
    """Response for submitted scam reports."""
    report_id: str
    status: str = "submitted"
    message: str = "Thank you for reporting. Your anonymous report helps protect other citizens."


class HealthResponse(BaseModel):
    """Service health check response."""
    status: str = "healthy"
    version: str = "1.0.0"
    timestamp: str
