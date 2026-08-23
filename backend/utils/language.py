"""
SurakshaNet — Language Detection
Single source of truth for language identification across all pipelines.
Ref: Phase 6 Step 6.4, Phase 14 Step 14.1
"""

import re
from typing import Tuple


# Unicode ranges for Indian scripts
DEVANAGARI_RANGE = re.compile(r"[\u0900-\u097F]")
TAMIL_RANGE = re.compile(r"[\u0B80-\u0BFF]")
TELUGU_RANGE = re.compile(r"[\u0C00-\u0C7F]")

# Common Hindi words for Hinglish detection
HINDI_MARKERS = {
    "hai", "ka", "ki", "ke", "se", "ko", "me", "par", "nahi", "kya",
    "aur", "ye", "wo", "bhi", "toh", "na", "mat", "karo", "karna",
    "hoga", "tha", "thi", "raha", "rahi", "wala", "wali", "abhi",
    "yaar", "bhai", "didi", "ji", "accha", "theek", "paisa", "rupee"
}


def detect_language(text: str, hint: str = "auto") -> Tuple[str, float]:
    """
    Detect the primary language of a message.
    
    Returns (language_code, confidence).
    Supports: en, hi, ta, te, and code-mixed 'hinglish'.
    
    Uses the language hint when provided, falls back to automatic detection.
    This function is the single source of truth for language routing.
    """
    if not text or not text.strip():
        return ("en", 0.5)

    # If a specific hint is provided (not 'auto'), use it with high confidence
    if hint and hint != "auto" and hint in ("en", "hi", "ta", "te"):
        return (hint, 0.9)

    # Count script-specific characters
    devanagari_count = len(DEVANAGARI_RANGE.findall(text))
    tamil_count = len(TAMIL_RANGE.findall(text))
    telugu_count = len(TELUGU_RANGE.findall(text))
    total_chars = len(text.strip())

    if total_chars == 0:
        return ("en", 0.5)

    # Check for Devanagari script (Hindi)
    if devanagari_count / total_chars > 0.3:
        return ("hi", 0.85)

    # Check for Tamil script
    if tamil_count / total_chars > 0.3:
        return ("ta", 0.85)

    # Check for Telugu script
    if telugu_count / total_chars > 0.3:
        return ("te", 0.85)

    # Check for code-mixed Hinglish (Latin script with Hindi words)
    words = set(text.lower().split())
    hindi_word_count = len(words & HINDI_MARKERS)

    if hindi_word_count >= 2 and devanagari_count == 0:
        # Latin-script text with multiple Hindi markers = Hinglish
        confidence = min(0.8, 0.4 + hindi_word_count * 0.1)
        return ("hi", confidence)  # Route to Hindi templates

    # Default to English
    return ("en", 0.7)


def get_supported_languages():
    """Return list of supported language codes for validation."""
    return ["en", "hi", "ta", "te"]
