"""
SurakshaNet — Fixed Red-Flag Code Registry
Shared across ALL pipelines. No free-text codes allowed.
Ref: Phase 6 Step 6.8, docs/red-flag-codes.md
"""


# ============================================================
# TEXT PIPELINE CODES (Phase 6)
# ============================================================
URGENCY_LANGUAGE = "URGENCY_LANGUAGE"
IMPERSONATION_ATTEMPT = "IMPERSONATION_ATTEMPT"
PAYMENT_REQUEST = "PAYMENT_REQUEST"
OTP_FRAUD = "OTP_FRAUD"
REWARD_SCAM = "REWARD_SCAM"
COURIER_SCAM = "COURIER_SCAM"
FAKE_SUPPORT = "FAKE_SUPPORT"
EMOTIONAL_MANIPULATION = "EMOTIONAL_MANIPULATION"
CORPUS_MATCH = "CORPUS_MATCH"
SUSPICIOUS_LINK = "SUSPICIOUS_LINK"

# ============================================================
# URL PIPELINE CODES (Phase 7)
# ============================================================
SAFE_BROWSING_MALICIOUS = "SAFE_BROWSING_MALICIOUS"
DOMAIN_MISMATCH = "DOMAIN_MISMATCH"
BANK_DOMAIN_MISMATCH = "BANK_DOMAIN_MISMATCH"
GOV_DOMAIN_MISMATCH = "GOV_DOMAIN_MISMATCH"
KNOWN_MALICIOUS_URL = "KNOWN_MALICIOUS_URL"

# ============================================================
# MEDIA PIPELINE CODES (Phases 9-11)
# ============================================================
DEEPFAKE_ARTIFACT = "DEEPFAKE_ARTIFACT"
LIGHTING_INCONSISTENCY = "LIGHTING_INCONSISTENCY"
COMPRESSION_ANOMALY = "COMPRESSION_ANOMALY"
BLENDING_ARTIFACT = "BLENDING_ARTIFACT"
VOICE_CLONE_DETECTED = "VOICE_CLONE_DETECTED"
LOW_QUALITY_INPUT = "LOW_QUALITY_INPUT"

# ============================================================
# META CODES
# ============================================================
NO_FACE_DETECTED = "NO_FACE_DETECTED"
PARTIAL_ANALYSIS = "PARTIAL_ANALYSIS"


# Complete set of all valid codes for validation
ALL_CODES = {
    URGENCY_LANGUAGE, IMPERSONATION_ATTEMPT, PAYMENT_REQUEST,
    OTP_FRAUD, REWARD_SCAM, COURIER_SCAM, FAKE_SUPPORT,
    EMOTIONAL_MANIPULATION, CORPUS_MATCH, SUSPICIOUS_LINK,
    SAFE_BROWSING_MALICIOUS, DOMAIN_MISMATCH, BANK_DOMAIN_MISMATCH,
    GOV_DOMAIN_MISMATCH, KNOWN_MALICIOUS_URL,
    DEEPFAKE_ARTIFACT, LIGHTING_INCONSISTENCY, COMPRESSION_ANOMALY,
    BLENDING_ARTIFACT, VOICE_CLONE_DETECTED, LOW_QUALITY_INPUT,
    NO_FACE_DETECTED, PARTIAL_ANALYSIS,
}


def is_valid_code(code: str) -> bool:
    """Check if a code is in the fixed code registry."""
    return code in ALL_CODES
