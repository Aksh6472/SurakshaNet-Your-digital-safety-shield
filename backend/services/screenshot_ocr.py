"""
SurakshaNet — Screenshot OCR Pipeline (Phase 8)
Extracts text via Gemini Multimodal OCR → feeds to text pipeline → merges results.
Ref: Phase 8 Steps 8.1–8.7
"""

import base64
import logging
from typing import Dict, Any

from backend.services.ai_clients import gemini_client
from backend.services.text_analysis import analyze_text
from backend.utils.normalization import clean_ocr_text
from backend.utils.hashing import sha256_hash
from backend.data.red_flag_codes import PARTIAL_ANALYSIS

logger = logging.getLogger(__name__)


async def analyze_screenshot(
    image_bytes: bytes,
    language_hint: str = "auto"
) -> Dict[str, Any]:
    """
    Screenshot OCR analysis pipeline.
    
    Flow:
    1. Send image to Gemini Multimodal for OCR
    2. Clean extracted text (remove OCR artifacts)
    3. Feed cleaned text to text analysis pipeline
    4. Merge visual and text findings
    """
    content_hash = sha256_hash(base64.b64encode(image_bytes).decode()[:1000])

    try:
        # Step 1: Gemini Multimodal OCR
        ocr_result = await gemini_client.analyze_image(image_bytes, analysis_type="ocr")
        extracted_text = ocr_result.get("extracted_text", "")

        if not extracted_text or len(extracted_text.strip()) < 5:
            return {
                "risk_score": 5,
                "red_flags": [],
                "content_hash": content_hash,
                "language": "en",
                "embedded_urls": [],
                "is_partial": True,
                "pipeline": "screenshot"
            }

        # Step 2: Clean OCR text
        cleaned_text = clean_ocr_text(extracted_text)

        # Step 3: Run through text analysis pipeline
        text_result = await analyze_text(cleaned_text, language_hint)

        # Step 4: Merge results
        text_result["pipeline"] = "screenshot"
        text_result["content_hash"] = content_hash

        # Add visual context flag if suspicious
        if ocr_result.get("has_suspicious_elements"):
            text_result["red_flags"].append({
                "code": "IMPERSONATION_ATTEMPT",
                "confidence": 0.55,
                "detail": {"visual_note": ocr_result.get("visual_notes", "")}
            })
            text_result["risk_score"] = min(100, text_result["risk_score"] + 10)

        return text_result

    except Exception as e:
        logger.error(f"Screenshot analysis failed: {type(e).__name__}")
        return {
            "risk_score": 15,
            "red_flags": [{"code": PARTIAL_ANALYSIS, "confidence": 1.0, "detail": None}],
            "content_hash": content_hash,
            "language": "en",
            "embedded_urls": [],
            "is_partial": True,
            "pipeline": "screenshot"
        }
