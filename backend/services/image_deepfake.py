"""
SurakshaNet — Image Deepfake Detection Pipeline (Phase 9)
Face detection → Gemini Multimodal artifact analysis.
Ref: Phase 9 Steps 9.1–9.7
"""

import base64
import logging
from typing import Dict, Any, List

from backend.services.ai_clients import gemini_client
from backend.utils.hashing import sha256_hash
from backend.data.red_flag_codes import (
    DEEPFAKE_ARTIFACT, LIGHTING_INCONSISTENCY,
    COMPRESSION_ANOMALY, BLENDING_ARTIFACT,
    NO_FACE_DETECTED, LOW_QUALITY_INPUT, PARTIAL_ANALYSIS
)

logger = logging.getLogger(__name__)

# Mapping from Gemini artifact types to our fixed codes
ARTIFACT_TYPE_MAP = {
    "LIGHTING_INCONSISTENCY": LIGHTING_INCONSISTENCY,
    "COMPRESSION_ANOMALY": COMPRESSION_ANOMALY,
    "BLENDING_ARTIFACT": BLENDING_ARTIFACT,
}


async def analyze_image(image_bytes: bytes) -> Dict[str, Any]:
    """
    Image deepfake detection pipeline.
    
    Flow:
    1. Compute content hash
    2. Call Gemini Multimodal for artifact analysis
    3. Map findings to red-flag codes
    4. Compute risk score
    """
    content_hash = sha256_hash(base64.b64encode(image_bytes).decode()[:1000])

    try:
        # Step 2: Gemini Multimodal deepfake analysis
        result = await gemini_client.analyze_image(image_bytes, analysis_type="deepfake")

        red_flags: List[Dict] = []

        # Check if face was detected
        if not result.get("has_face", False):
            return {
                "risk_score": 5,
                "red_flags": [{"code": NO_FACE_DETECTED, "confidence": 1.0, "detail": None}],
                "content_hash": content_hash,
                "language": "en",
                "embedded_urls": [],
                "is_partial": False,
                "pipeline": "image"
            }

        # Map artifacts to red-flag codes
        for artifact in result.get("artifacts", []):
            artifact_type = artifact.get("type", "")
            confidence = artifact.get("confidence", 0.0)
            code = ARTIFACT_TYPE_MAP.get(artifact_type, DEEPFAKE_ARTIFACT)

            if confidence >= 0.3:
                red_flags.append({
                    "code": code,
                    "confidence": round(min(1.0, max(0.0, confidence)), 2),
                    "detail": {"description": artifact.get("description", "")}
                })

        # If overall manipulation confidence is high, add general deepfake flag
        overall_conf = result.get("overall_manipulation_confidence", 0.0)
        if overall_conf >= 0.5 and not any(f["code"] == DEEPFAKE_ARTIFACT for f in red_flags):
            red_flags.append({
                "code": DEEPFAKE_ARTIFACT,
                "confidence": round(overall_conf, 2),
                "detail": None
            })

        # Sort by confidence
        red_flags.sort(key=lambda f: f["confidence"], reverse=True)

        # Compute risk score
        risk_score = _compute_image_risk_score(red_flags, overall_conf)

        return {
            "risk_score": risk_score,
            "red_flags": red_flags,
            "content_hash": content_hash,
            "language": "en",
            "embedded_urls": [],
            "is_partial": False,
            "pipeline": "image"
        }

    except Exception as e:
        logger.error(f"Image analysis failed: {type(e).__name__}")
        return {
            "risk_score": 15,
            "red_flags": [{"code": PARTIAL_ANALYSIS, "confidence": 1.0, "detail": None}],
            "content_hash": content_hash,
            "language": "en",
            "embedded_urls": [],
            "is_partial": True,
            "pipeline": "image"
        }


def _compute_image_risk_score(red_flags: List[Dict], overall_conf: float) -> int:
    """Compute risk score for image deepfake analysis."""
    if not red_flags:
        return 8  # No manipulation signs found

    base_score = overall_conf * 60
    flag_bonus = sum(f["confidence"] * 15 for f in red_flags)
    multi_artifact_bonus = len(red_flags) * 5

    return min(100, max(0, int(round(base_score + flag_bonus + multi_artifact_bonus))))
