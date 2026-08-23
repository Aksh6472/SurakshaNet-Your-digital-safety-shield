"""
SurakshaNet — Recommendation Mapping
Maps red-flag categories to specific recommended actions.
Every possible combination maps to exactly one action.
Ref: Phase 6 Step 6.10, Phase 13 Step 13.6
"""

from backend.data.red_flag_codes import *

# ============================================================
# RECOMMENDED ACTION IDENTIFIERS
# ============================================================
DO_NOT_CLICK = "do_not_click"
VERIFY_OFFICIAL_CHANNEL = "verify_official_channel"
NEVER_SHARE_OTP = "never_share_otp"
VERIFY_DELIVERY = "verify_delivery"
IGNORE_REWARD = "ignore_reward"
DO_NOT_PAY = "do_not_pay"
EXERCISE_CAUTION = "exercise_caution"
NO_ACTION_NEEDED = "no_action_needed"


# ============================================================
# CODE → RECOMMENDED ACTION MAPPING
# Priority order: first match wins (more specific codes first)
# ============================================================
CODE_TO_ACTION = {
    # Highest urgency: dangerous links
    SAFE_BROWSING_MALICIOUS: DO_NOT_CLICK,
    BANK_DOMAIN_MISMATCH: DO_NOT_CLICK,
    GOV_DOMAIN_MISMATCH: DO_NOT_CLICK,
    KNOWN_MALICIOUS_URL: DO_NOT_CLICK,
    SUSPICIOUS_LINK: DO_NOT_CLICK,

    # Financial safety
    OTP_FRAUD: NEVER_SHARE_OTP,
    PAYMENT_REQUEST: DO_NOT_PAY,

    # Specific scam types
    COURIER_SCAM: VERIFY_DELIVERY,
    REWARD_SCAM: IGNORE_REWARD,

    # Identity verification
    IMPERSONATION_ATTEMPT: VERIFY_OFFICIAL_CHANNEL,
    FAKE_SUPPORT: VERIFY_OFFICIAL_CHANNEL,
    DOMAIN_MISMATCH: VERIFY_OFFICIAL_CHANNEL,

    # Manipulation patterns
    URGENCY_LANGUAGE: VERIFY_OFFICIAL_CHANNEL,
    EMOTIONAL_MANIPULATION: VERIFY_OFFICIAL_CHANNEL,
    CORPUS_MATCH: VERIFY_OFFICIAL_CHANNEL,

    # Media manipulation
    DEEPFAKE_ARTIFACT: EXERCISE_CAUTION,
    LIGHTING_INCONSISTENCY: EXERCISE_CAUTION,
    COMPRESSION_ANOMALY: EXERCISE_CAUTION,
    BLENDING_ARTIFACT: EXERCISE_CAUTION,
    VOICE_CLONE_DETECTED: EXERCISE_CAUTION,

    # Informational
    LOW_QUALITY_INPUT: EXERCISE_CAUTION,
    NO_FACE_DETECTED: NO_ACTION_NEEDED,
    PARTIAL_ANALYSIS: EXERCISE_CAUTION,
}


def get_recommended_action(red_flag_codes: list) -> str:
    """
    Select the single most appropriate recommended action for a set of red flags.
    Uses priority ordering: more urgent actions override less urgent ones.
    
    Returns the action identifier string.
    """
    if not red_flag_codes:
        return NO_ACTION_NEEDED

    # Priority order from most to least urgent
    priority = [
        DO_NOT_CLICK,
        NEVER_SHARE_OTP,
        DO_NOT_PAY,
        VERIFY_DELIVERY,
        IGNORE_REWARD,
        VERIFY_OFFICIAL_CHANNEL,
        EXERCISE_CAUTION,
        NO_ACTION_NEEDED,
    ]

    # Find the highest-priority action among all red flags
    actions_found = set()
    for code in red_flag_codes:
        action = CODE_TO_ACTION.get(code, EXERCISE_CAUTION)
        actions_found.add(action)

    for action in priority:
        if action in actions_found:
            return action

    return NO_ACTION_NEEDED
