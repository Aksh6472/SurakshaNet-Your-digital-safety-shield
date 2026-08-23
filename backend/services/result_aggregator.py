"""
SurakshaNet — AI Decision Engine / Result Aggregator (Phase 12)
Weighted ensemble scoring across all pipeline signals → risk classification.
Ref: Phase 12 Steps 12.1–12.9
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


# ============================================================
# VERDICT THRESHOLDS
# ============================================================
VERDICT_THRESHOLDS = {
    "Low": (0, 25),
    "Medium": (26, 50),
    "High": (51, 75),
    "Critical": (76, 100),
}


def classify_verdict(risk_score: int) -> str:
    """
    Classify a risk score into a verdict label.
    Ref: Phase 12 Step 12.4
    """
    for verdict, (low, high) in VERDICT_THRESHOLDS.items():
        if low <= risk_score <= high:
            return verdict
    return "Critical" if risk_score > 100 else "Low"


def aggregate_results(pipeline_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Weighted ensemble aggregation across multiple pipeline outputs.
    
    Used when a single submission triggers multiple pipelines:
    - Text + URL (when text contains embedded URLs)
    - Screenshot = OCR + Text
    - Video = Frames + Audio
    
    Returns unified result with:
    - Combined risk score
    - Merged and deduplicated red flags
    - Verdict classification
    - Partial analysis indicator
    
    Ref: Phase 12 Steps 12.1–12.9
    """
    if not pipeline_results:
        return _empty_aggregation()

    if len(pipeline_results) == 1:
        result = pipeline_results[0]
        result["verdict"] = classify_verdict(result.get("risk_score", 0))
        return result

    # Pipeline weights for ensemble scoring
    weights = {
        "text": 0.35,
        "url": 0.30,
        "screenshot": 0.35,
        "image": 0.40,
        "audio": 0.35,
        "video": 0.45,
    }

    # Weighted average of risk scores
    total_weight = 0
    weighted_sum = 0

    for result in pipeline_results:
        pipeline = result.get("pipeline", "text")
        weight = weights.get(pipeline, 0.3)
        risk = result.get("risk_score", 0)

        weighted_sum += risk * weight
        total_weight += weight

    combined_score = int(round(weighted_sum / max(total_weight, 0.01)))
    combined_score = min(100, max(0, combined_score))

    # Merge and deduplicate red flags
    merged_flags = _merge_red_flags(pipeline_results)

    # Check for partial analysis
    is_partial = any(r.get("is_partial", False) for r in pipeline_results)

    # Determine primary language
    language = _determine_language(pipeline_results)

    # Collect all embedded URLs
    all_urls = []
    for r in pipeline_results:
        all_urls.extend(r.get("embedded_urls", []))

    # Use the first available content hash
    content_hash = next(
        (r.get("content_hash", "") for r in pipeline_results if r.get("content_hash")),
        ""
    )

    return {
        "risk_score": combined_score,
        "verdict": classify_verdict(combined_score),
        "red_flags": merged_flags,
        "content_hash": content_hash,
        "language": language,
        "embedded_urls": list(set(all_urls)),
        "is_partial": is_partial,
        "pipeline": "+".join(r.get("pipeline", "unknown") for r in pipeline_results)
    }


def _merge_red_flags(results: List[Dict]) -> List[Dict]:
    """
    Merge red flags across pipelines.
    Keep the highest-confidence version of each code.
    Sort by confidence descending.
    """
    best_flags = {}

    for result in results:
        for flag in result.get("red_flags", []):
            code = flag["code"]
            if code not in best_flags or flag["confidence"] > best_flags[code]["confidence"]:
                best_flags[code] = flag

    merged = sorted(best_flags.values(), key=lambda f: f["confidence"], reverse=True)
    return merged


def _determine_language(results: List[Dict]) -> str:
    """Determine the primary language from multiple pipeline results."""
    for result in results:
        lang = result.get("language", "en")
        if lang != "en":  # Prefer non-English detection (more specific)
            return lang
    return "en"


def _empty_aggregation() -> Dict[str, Any]:
    """Return empty aggregation result."""
    return {
        "risk_score": 0,
        "verdict": "Low",
        "red_flags": [],
        "content_hash": "",
        "language": "en",
        "embedded_urls": [],
        "is_partial": True,
        "pipeline": "none"
    }
