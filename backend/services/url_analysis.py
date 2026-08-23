"""
SurakshaNet — URL Phishing Detection Pipeline (Phase 7)
Normalizes URL → Safe Browsing → typosquat detection → BigQuery lookup.
Ref: Phase 7 Steps 7.1–7.10
"""

import json
import os
import logging
from typing import Dict, Any, List
from urllib.parse import urlparse

from backend.utils.normalization import normalize_url
from backend.utils.hashing import sha256_hash
from backend.services.ai_clients import safe_browsing_client
from backend.data.red_flag_codes import (
    SAFE_BROWSING_MALICIOUS, DOMAIN_MISMATCH,
    BANK_DOMAIN_MISMATCH, GOV_DOMAIN_MISMATCH,
    KNOWN_MALICIOUS_URL
)

logger = logging.getLogger(__name__)

# Load official domains on module load
_official_domains = []
_domains_file = os.path.join(os.path.dirname(__file__), "..", "data", "official_domains.json")
try:
    with open(_domains_file, "r", encoding="utf-8") as f:
        _official_domains = json.load(f)
except Exception:
    logger.warning("Could not load official_domains.json, typosquat detection will be limited")


def _extract_domain(url: str) -> str:
    """Extract the domain portion from a URL."""
    try:
        parsed = urlparse(url if "://" in url else f"https://{url}")
        domain = parsed.netloc or parsed.path.split("/")[0]
        domain = domain.lower().strip()
        if domain.startswith("www."):
            domain = domain[4:]
        return domain
    except Exception:
        return url.lower().strip()


def _levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein edit distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    prev_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row

    return prev_row[-1]


def _check_typosquat(domain: str) -> List[Dict[str, Any]]:
    """
    Check if a domain is a typosquat of any official domain.
    Uses Levenshtein edit distance with a threshold of 3.
    Ref: Phase 7 Step 7.5
    """
    findings = []

    for entry in _official_domains:
        official_domain = entry["domain"].lower()
        institution = entry["institution_name"]
        category = entry["category"]

        # Skip exact matches (the user's URL IS the official domain)
        if domain == official_domain:
            continue

        # Calculate edit distance
        distance = _levenshtein_distance(domain, official_domain)

        # Threshold: close enough to be a typosquat
        if distance <= 3 and distance > 0:
            confidence = max(0.5, 1.0 - (distance * 0.15))

            if category == "bank":
                code = BANK_DOMAIN_MISMATCH
            elif category == "government":
                code = GOV_DOMAIN_MISMATCH
            else:
                code = DOMAIN_MISMATCH

            findings.append({
                "code": code,
                "confidence": round(confidence, 2),
                "detail": {
                    "suspicious_domain": domain,
                    "legitimate_domain": official_domain,
                    "institution_name": institution,
                    "edit_distance": distance
                }
            })

    # Sort by confidence descending, return top findings
    findings.sort(key=lambda f: f["confidence"], reverse=True)
    return findings[:3]  # Max 3 typosquat matches


async def analyze_url(raw_url: str) -> Dict[str, Any]:
    """
    Full URL phishing detection pipeline.
    
    Flow:
    1. Normalize URL
    2. Extract domain
    3. Safe Browsing API check
    4. Typosquat detection (edit distance)
    5. Compile red flags
    6. Compute risk score
    
    Returns the same structure as text_analysis for aggregation.
    """
    # Step 1: Normalize
    normalized = normalize_url(raw_url)
    content_hash = sha256_hash(normalized)

    # Step 2: Extract domain
    domain = _extract_domain(normalized)

    red_flags = []

    # Step 3: Safe Browsing API
    sb_result = await safe_browsing_client.check_url(normalized)
    if sb_result.get("is_malicious"):
        red_flags.append({
            "code": SAFE_BROWSING_MALICIOUS,
            "confidence": 0.95,
            "detail": {"source": "Google Safe Browsing"}
        })

    # Step 4: Typosquat detection
    typosquat_findings = _check_typosquat(domain)
    red_flags.extend(typosquat_findings)

    # Step 5: Check if domain is in the official list (positive signal)
    is_official = any(
        entry["domain"].lower() == domain
        for entry in _official_domains
    )

    # Step 6: Compute risk score
    risk_score = _compute_url_risk_score(red_flags, is_official)

    return {
        "risk_score": risk_score,
        "red_flags": red_flags,
        "content_hash": content_hash,
        "language": "en",  # URLs are language-agnostic
        "embedded_urls": [normalized],
        "is_partial": False,
        "pipeline": "url"
    }


def _compute_url_risk_score(red_flags: List[Dict], is_official: bool) -> int:
    """Compute risk score for URL analysis."""
    if is_official and not red_flags:
        return 2  # Known-good domain

    if not red_flags:
        return 10  # Unknown domain, no red flags

    weights = {
        SAFE_BROWSING_MALICIOUS: 1.5,
        BANK_DOMAIN_MISMATCH: 1.3,
        GOV_DOMAIN_MISMATCH: 1.3,
        DOMAIN_MISMATCH: 1.1,
        KNOWN_MALICIOUS_URL: 1.4,
    }

    weighted_sum = sum(
        flag["confidence"] * weights.get(flag["code"], 1.0) * 35
        for flag in red_flags
    )

    return min(100, max(0, int(round(weighted_sum))))
