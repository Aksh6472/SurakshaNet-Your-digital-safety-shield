"""
SurakshaNet — Report Route
POST /v1/report — Submit confirmed scam report with dual consent.
"""

import uuid
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from backend.schemas.request import ReportRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["Report"])


@router.post("/report")
async def submit_report(request: ReportRequest):
    """
    Submit a confirmed scam report.
    
    Requires BOTH:
    - user_confirmed_scam: true
    - consent_share_with_cybercrime_cell: true
    
    Missing or false values are rejected at the schema validation level.
    Ref: PLANNING.md Section 1.8 (Advisory-Only Constraint)
    """
    # Schema validation already ensures both booleans are True
    # This route only fires if both consent flags pass validation

    report_id = f"rpt-{uuid.uuid4().hex[:12]}"

    logger.info(
        "Scam report submitted",
        extra={
            "report_id": report_id,
            "request_id": request.request_id,
        }
    )

    # In production: write to BigQuery report_events table
    # For hackathon: log the report
    return {
        "report_id": report_id,
        "status": "submitted",
        "message": "Thank you for reporting. Your anonymous report helps protect other citizens."
    }
