"""
SurakshaNet — Response Composer (Phase 13)
Transforms internal pipeline results into the final citizen-facing response.
Uses human-reviewed templates — never raw model output.
Ref: Phase 13 Steps 13.1–13.8
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any, List

from backend.schemas.response import AnalysisResponse, RedFlag
from backend.data.red_flag_codes import is_valid_code
from backend.data.recommendation_map import get_recommended_action
from backend.data.explanation_templates import (
    get_explanation, get_recommendation, get_verdict_text
)

logger = logging.getLogger(__name__)


def compose_response(
    request_id: str,
    aggregated_result: Dict[str, Any],
    content_type: str
) -> AnalysisResponse:
    """
    Compose the final citizen-facing response from aggregated analysis results.
    
    All text in the response comes from human-reviewed templates.
    Raw model explanations are NEVER exposed to citizens.
    
    Ref: Phase 13 Step 13.1
    """
    risk_score = aggregated_result.get("risk_score", 0)
    verdict = aggregated_result.get("verdict", "Low")
    language = aggregated_result.get("language", "en")
    is_partial = aggregated_result.get("is_partial", False)
    raw_flags = aggregated_result.get("red_flags", [])

    # Step 1: Convert raw flags to templated RedFlag objects
    red_flags = _build_red_flags(raw_flags, language)

    # Step 2: Determine recommended action
    flag_codes = [f.code for f in red_flags]
    recommended_action = get_recommended_action(flag_codes)

    # Step 3: Get localized action text
    action_text = get_recommendation(recommended_action, language)

    # Step 4: Build response
    response = AnalysisResponse(
        request_id=request_id,
        risk_score=risk_score,
        verdict=verdict,
        red_flags=red_flags,
        recommended_action=recommended_action,
        action_text=action_text,
        content_type=content_type,
        language=language,
        is_partial=is_partial,
        report_option="/v1/report",
        timestamp=datetime.now(timezone.utc).isoformat()
    )

    return response


def _build_red_flags(raw_flags: List[Dict], language: str) -> List[RedFlag]:
    """
    Convert raw pipeline flags to templated RedFlag objects.
    Each flag gets a human-reviewed explanation from the template registry.
    """
    red_flags = []

    for flag in raw_flags:
        code = flag.get("code", "")

        if not is_valid_code(code):
            logger.warning(f"Skipping invalid code in response composition: {code}")
            continue

        # Get human-reviewed explanation (falls back to English)
        explanation = get_explanation(
            code=code,
            language=language,
            detail=flag.get("detail")
        )

        red_flags.append(RedFlag(
            code=code,
            explanation=explanation,
            confidence=flag.get("confidence", 0.5),
            detail=flag.get("detail")
        ))

    return red_flags
