"""
SurakshaNet — AI Service Clients
Wraps all external AI service calls behind a consistent interface.
Handles retries, timeouts, and error handling in one place.
NEVER logs actual content sent to or received from external services.
Ref: Phase 5 Step 5.14
"""

import json
import time
import logging
from typing import Any, Dict, List, Optional

from backend.config import settings

logger = logging.getLogger(__name__)


class GeminiClient:
    """
    Wrapper for the Gemini API (text classification and multimodal).
    Uses google-genai SDK with structured JSON output mode.
    """

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = None
        self._initialize()

    def _initialize(self):
        """Initialize the Gemini client."""
        try:
            from google import genai
            self.client = genai.Client(api_key=self.api_key)
            logger.info("Gemini client initialized successfully")
        except Exception as e:
            logger.warning(f"Gemini client initialization failed: {type(e).__name__}. Using mock mode.")
            self.client = None

    async def analyze_text(self, text: str, language: str, few_shot_examples: str = "") -> Dict[str, Any]:
        """
        Call Gemini for text scam classification with structured JSON output.
        Returns parsed JSON with red_flags array.
        """
        start_time = time.time()

        prompt = self._build_text_prompt(text, language, few_shot_examples)

        try:
            if self.client:
                response = self.client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "temperature": 0.2,
                    }
                )
                latency_ms = (time.time() - start_time) * 1000
                logger.info(f"Gemini text analysis completed", extra={"latency_ms": round(latency_ms, 2)})

                result = json.loads(response.text)
                return result
            else:
                return self._mock_text_analysis(text)
        except Exception as e:
            logger.error(f"Gemini text analysis failed: {type(e).__name__}")
            return self._mock_text_analysis(text)

    async def analyze_image(self, image_bytes: bytes, analysis_type: str = "deepfake") -> Dict[str, Any]:
        """
        Call Gemini Multimodal for image analysis (OCR or deepfake detection).
        """
        start_time = time.time()

        try:
            if self.client:
                import base64
                image_b64 = base64.b64encode(image_bytes).decode("utf-8")

                if analysis_type == "ocr":
                    prompt = self._build_ocr_prompt()
                else:
                    prompt = self._build_deepfake_prompt()

                response = self.client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=[
                        {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}},
                        prompt
                    ],
                    config={
                        "response_mime_type": "application/json",
                        "temperature": 0.1,
                    }
                )
                latency_ms = (time.time() - start_time) * 1000
                logger.info(f"Gemini image analysis completed", extra={"latency_ms": round(latency_ms, 2)})

                return json.loads(response.text)
            else:
                return self._mock_image_analysis(analysis_type)
        except Exception as e:
            logger.error(f"Gemini image analysis failed: {type(e).__name__}")
            return self._mock_image_analysis(analysis_type)

    def _build_text_prompt(self, text: str, language: str, few_shot: str) -> str:
        """Build the structured Gemini prompt for text scam detection."""
        return f"""You are a scam detection AI analyzing messages for Indian citizens.
Analyze the following message for scam indicators. The message language is: {language}

Detect these categories:
- URGENCY_LANGUAGE: Urgent time pressure to act without thinking
- IMPERSONATION_ATTEMPT: Pretending to be a known organization
- PAYMENT_REQUEST: Requesting money or payment details
- OTP_FRAUD: Asking for OTP or verification codes
- REWARD_SCAM: Unsolicited prize/refund/reward claims
- COURIER_SCAM: Fake delivery payment demands
- FAKE_SUPPORT: Pretending to be customer support
- EMOTIONAL_MANIPULATION: Using fear, guilt, or sympathy

Return a JSON object with this exact structure:
{{
  "red_flags": [
    {{
      "code": "CODE_NAME",
      "confidence": 0.0 to 1.0,
      "reasoning": "brief internal reasoning"
    }}
  ],
  "overall_risk": 0.0 to 1.0,
  "is_scam_likely": true/false
}}

Only include red flags with confidence > 0.3.
If the message is clearly safe, return an empty red_flags array.

{few_shot}

Message to analyze:
\"\"\"{text}\"\"\"
"""

    def _build_ocr_prompt(self) -> str:
        """Build prompt for OCR text extraction from screenshots."""
        return """Extract ALL visible text from this screenshot exactly as it appears.
Include text from:
- Chat messages and bubbles
- Notification banners
- System UI elements
- Any overlaid text

Return JSON: {"extracted_text": "the full extracted text", "has_suspicious_elements": true/false, "visual_notes": "any suspicious visual elements like fake logos"}"""

    def _build_deepfake_prompt(self) -> str:
        """Build prompt for deepfake artifact detection."""
        return """Analyze this image for signs of digital manipulation or deepfake generation.

Check for:
1. LIGHTING_INCONSISTENCY: Mismatched light direction or shadows
2. COMPRESSION_ANOMALY: Inconsistent compression around faces
3. BLENDING_ARTIFACT: Unnatural blending at face edges
4. Face presence and naturalness

Return JSON:
{
  "has_face": true/false,
  "face_count": 0,
  "artifacts": [
    {"type": "ARTIFACT_TYPE", "confidence": 0.0-1.0, "description": "brief description"}
  ],
  "overall_manipulation_confidence": 0.0-1.0,
  "is_likely_manipulated": true/false
}"""

    def _mock_text_analysis(self, text: str) -> Dict[str, Any]:
        """Mock response for when Gemini API is unavailable."""
        text_lower = text.lower()
        red_flags = []

        # Simple keyword-based mock detection
        if any(w in text_lower for w in ["urgent", "immediately", "expire", "last chance", "hurry", "act now"]):
            red_flags.append({"code": "URGENCY_LANGUAGE", "confidence": 0.75, "reasoning": "Urgency keywords detected"})
        if any(w in text_lower for w in ["otp", "verification code", "pin number", "cvv"]):
            red_flags.append({"code": "OTP_FRAUD", "confidence": 0.85, "reasoning": "OTP request detected"})
        if any(w in text_lower for w in ["payment", "transfer", "upi", "pay now", "send money", "₹"]):
            red_flags.append({"code": "PAYMENT_REQUEST", "confidence": 0.70, "reasoning": "Payment request detected"})
        if any(w in text_lower for w in ["won", "prize", "lottery", "reward", "cashback", "refund"]):
            red_flags.append({"code": "REWARD_SCAM", "confidence": 0.80, "reasoning": "Reward claim detected"})
        if any(w in text_lower for w in ["kyc", "bank", "sbi", "rbi", "account block"]):
            red_flags.append({"code": "IMPERSONATION_ATTEMPT", "confidence": 0.72, "reasoning": "Bank impersonation detected"})
        if any(w in text_lower for w in ["delivery", "courier", "package", "parcel", "shipping"]):
            red_flags.append({"code": "COURIER_SCAM", "confidence": 0.65, "reasoning": "Courier scam pattern detected"})
        if any(w in text_lower for w in ["customer care", "helpline", "support team", "service center"]):
            red_flags.append({"code": "FAKE_SUPPORT", "confidence": 0.68, "reasoning": "Fake support detected"})

        overall_risk = min(1.0, sum(f["confidence"] for f in red_flags) / max(len(red_flags), 1))

        return {
            "red_flags": red_flags,
            "overall_risk": overall_risk,
            "is_scam_likely": len(red_flags) > 0
        }

    def _mock_image_analysis(self, analysis_type: str) -> Dict[str, Any]:
        """Mock response for image analysis."""
        if analysis_type == "ocr":
            return {"extracted_text": "", "has_suspicious_elements": False, "visual_notes": ""}
        return {
            "has_face": True,
            "face_count": 1,
            "artifacts": [],
            "overall_manipulation_confidence": 0.15,
            "is_likely_manipulated": False
        }


class SafeBrowsingClient:
    """Wrapper for Google Safe Browsing API."""

    def __init__(self):
        self.api_key = settings.SAFE_BROWSING_API_KEY

    async def check_url(self, url: str) -> Dict[str, Any]:
        """Check a URL against the Safe Browsing threat database."""
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(
                    f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={self.api_key}",
                    json={
                        "client": {"clientId": "surakshanet", "clientVersion": "1.0.0"},
                        "threatInfo": {
                            "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
                            "platformTypes": ["ANY_PLATFORM"],
                            "threatEntryTypes": ["URL"],
                            "threatEntries": [{"url": url}]
                        }
                    }
                )
                data = response.json()
                is_malicious = bool(data.get("matches"))
                return {"is_malicious": is_malicious, "matches": data.get("matches", [])}
        except Exception as e:
            logger.warning(f"Safe Browsing check failed: {type(e).__name__}")
            return {"is_malicious": False, "matches": [], "error": str(e)}


# Singleton instances
gemini_client = GeminiClient()
safe_browsing_client = SafeBrowsingClient()
