"""
SurakshaNet — Text Scam Detection Pipeline (Phase 6)
Normalizes text → detects language → calls Gemini classification → extracts red flags.
Ref: Phase 6 Steps 6.1–6.11
"""

import logging
from typing import Dict, Any, List, Tuple

from backend.utils.normalization import normalize_text, extract_urls
from backend.utils.language import detect_language
from backend.utils.hashing import sha256_hash
from backend.services.ai_clients import gemini_client
from backend.data.red_flag_codes import (
    URGENCY_LANGUAGE, IMPERSONATION_ATTEMPT, PAYMENT_REQUEST,
    OTP_FRAUD, REWARD_SCAM, COURIER_SCAM, FAKE_SUPPORT,
    EMOTIONAL_MANIPULATION, CORPUS_MATCH, SUSPICIOUS_LINK,
    is_valid_code
)

logger = logging.getLogger(__name__)


async def analyze_text(
    raw_text: str,
    language_hint: str = "auto"
) -> Dict[str, Any]:
    """
    Full text scam detection pipeline.
    
    Flow:
    1. Normalize text (remove invisible chars, collapse whitespace)
    2. Detect language (auto or use hint)
    3. Compute content hash for caching
    4. Extract embedded URLs for cross-analysis
    5. Call Gemini for structured classification
    6. Validate and format red flags
    7. Compute risk score
    
    Returns: {
        "risk_score": int (0-100),
        "red_flags": [...],
        "content_hash": str,
        "language": str,
        "embedded_urls": [str],
        "is_partial": bool
    }
    """
    # Step 1: Normalize
    normalized = normalize_text(raw_text)
    if not normalized:
        return _empty_result()

    # Step 2: Detect language
    language, lang_confidence = detect_language(normalized, language_hint)

    # Step 3: Content hash for caching
    content_hash = sha256_hash(normalized)

    # Step 4: Extract embedded URLs
    embedded_urls = extract_urls(normalized)

    # Step 5: Gemini classification
    gemini_result = await gemini_client.analyze_text(normalized, language)

    # Step 6: Validate and format red flags
    red_flags = _validate_red_flags(gemini_result.get("red_flags", []))

    # Step 6b: Add SUSPICIOUS_LINK flag if URLs found
    if embedded_urls:
        # Check if any URL looks suspicious (basic heuristic)
        for url in embedded_urls:
            if _is_suspicious_url(url):
                red_flags.append({
                    "code": SUSPICIOUS_LINK,
                    "confidence": 0.60,
                    "detail": {"url": url}
                })
                break  # One flag is enough

    # Step 7: Compute risk score
    risk_score = _compute_text_risk_score(red_flags)

    return {
        "risk_score": risk_score,
        "red_flags": red_flags,
        "content_hash": content_hash,
        "language": language,
        "embedded_urls": embedded_urls,
        "is_partial": False,
        "pipeline": "text"
    }


def _validate_red_flags(raw_flags: List[Dict]) -> List[Dict]:
    """
    Validate red flags from Gemini output:
    - Only allow codes from the fixed registry
    - Enforce confidence range [0.0, 1.0]
    - Remove duplicates
    - Sort by confidence descending
    """
    valid_flags = []
    seen_codes = set()

    for flag in raw_flags:
        code = flag.get("code", "")
        confidence = flag.get("confidence", 0.0)

        # Skip invalid codes
        if not is_valid_code(code):
            logger.warning(f"Rejected invalid red-flag code from Gemini: {code}")
            continue

        # Skip duplicates
        if code in seen_codes:
            continue
        seen_codes.add(code)

        # Clamp confidence
        confidence = max(0.0, min(1.0, float(confidence)))

        # Only include flags above minimum threshold
        if confidence >= 0.3:
            valid_flags.append({
                "code": code,
                "confidence": round(confidence, 2),
                "detail": flag.get("detail")
            })

    # Sort by confidence descending
    valid_flags.sort(key=lambda f: f["confidence"], reverse=True)

    return valid_flags


def _compute_text_risk_score(red_flags: List[Dict]) -> int:
    """
    Compute risk score for text analysis.
    Uses weighted sum of flag confidences, capped at 100.
    """
    if not red_flags:
        return 5  # Minimal score (never return 0 — there's always residual uncertainty)

    # Weight multipliers for different categories
    weights = {
        OTP_FRAUD: 1.3,
        PAYMENT_REQUEST: 1.2,
        SAFE_BROWSING_MALICIOUS: 1.5,
        IMPERSONATION_ATTEMPT: 1.1,
        URGENCY_LANGUAGE: 0.9,
        REWARD_SCAM: 1.0,
        COURIER_SCAM: 1.0,
        FAKE_SUPPORT: 1.0,
        EMOTIONAL_MANIPULATION: 0.8,
        CORPUS_MATCH: 1.2,
        SUSPICIOUS_LINK: 0.7,
    }

    weighted_sum = sum(
        flag["confidence"] * weights.get(flag["code"], 1.0) * 30
        for flag in red_flags
    )

    # Multi-flag bonus: multiple red flags together increase concern
    if len(red_flags) >= 3:
        weighted_sum *= 1.15
    elif len(red_flags) >= 2:
        weighted_sum *= 1.05

    return min(100, max(0, int(round(weighted_sum))))


def _is_suspicious_url(url: str) -> bool:
    """Basic heuristic check for suspicious URL patterns."""
    url_lower = url.lower()
    suspicious_patterns = [
        "bit.ly", "tinyurl", "goo.gl", "t.co",
        "login", "verify", "update", "secure",
        "account", "kyc", "otp", "payment",
    ]
    return any(p in url_lower for p in suspicious_patterns)


def _empty_result() -> Dict[str, Any]:
    """Return empty result for empty input."""
    return {
        "risk_score": 0,
        "red_flags": [],
        "content_hash": "",
        "language": "en",
        "embedded_urls": [],
        "is_partial": False,
        "pipeline": "text"
    }
