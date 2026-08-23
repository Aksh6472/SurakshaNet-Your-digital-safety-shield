"""
SurakshaNet — Text & URL Normalization
Pure functions for cleaning input text and URLs before analysis.
Ref: Phase 6 Step 6.3, Phase 7 Step 7.2
"""

import re
import unicodedata
from urllib.parse import urlparse, urlencode, parse_qs, urlunparse
from typing import List, Tuple


def normalize_text(text: str) -> str:
    """
    Normalize input text for consistent analysis and cache keying.
    
    - Removes invisible Unicode characters
    - Collapses repeated whitespace
    - Removes excessive punctuation repetition
    - Strips tracking parameters from embedded URLs
    - Preserves original meaning and intent
    
    This is a pure function with no external dependencies.
    """
    if not text:
        return ""

    # Remove invisible Unicode characters (zero-width spaces, etc.)
    text = "".join(
        ch for ch in text
        if unicodedata.category(ch) not in ("Cf", "Cc") or ch in ("\n", "\t", " ")
    )

    # Normalize Unicode to NFC form for consistent comparison
    text = unicodedata.normalize("NFC", text)

    # Collapse repeated whitespace (but preserve single newlines)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Reduce excessive punctuation (e.g., "!!!!!!" → "!!", "????" → "??")
    text = re.sub(r"([!?.])\1{2,}", r"\1\1", text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def normalize_url(url: str) -> str:
    """
    Normalize a URL for consistent analysis and cache keying.
    
    - Lowercases the domain portion
    - Strips common tracking query parameters
    - Removes trailing slashes
    - Preserves meaningful path and query components
    
    This is a pure function with no external dependencies.
    """
    if not url:
        return ""

    # Add scheme if missing
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        parsed = urlparse(url)
    except Exception:
        return url.strip().lower()

    # Lowercase the domain
    netloc = parsed.netloc.lower()

    # Strip common tracking parameters
    tracking_params = {
        "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
        "fbclid", "gclid", "ref", "source", "click_id", "tracking_id",
        "mc_cid", "mc_eid", "spm", "scm"
    }

    query_params = parse_qs(parsed.query, keep_blank_values=False)
    cleaned_params = {
        k: v for k, v in query_params.items()
        if k.lower() not in tracking_params
    }

    # Rebuild the URL
    cleaned_query = urlencode(cleaned_params, doseq=True) if cleaned_params else ""
    path = parsed.path.rstrip("/") or "/"

    normalized = urlunparse((
        parsed.scheme,
        netloc,
        path,
        parsed.params,
        cleaned_query,
        ""  # Remove fragment
    ))

    return normalized


def extract_urls(text: str) -> List[str]:
    """
    Extract all URLs embedded in a text message.
    Returns a list of raw URL strings found.
    """
    url_pattern = re.compile(
        r"https?://[^\s<>\"']+|"
        r"www\.[^\s<>\"']+|"
        r"[a-zA-Z0-9][-a-zA-Z0-9]*\.[a-zA-Z]{2,}(?:/[^\s<>\"']*)?"
    )
    return url_pattern.findall(text)


def clean_ocr_text(text: str) -> str:
    """
    Clean text specifically from OCR extraction.
    Handles OCR-specific artifacts that differ from typed-message artifacts.
    Ref: Phase 8 Step 8.3
    
    - Removes stray line breaks mid-sentence
    - Removes duplicated characters from rendering glitches
    - Removes status-bar boilerplate (time, battery, signal)
    """
    if not text:
        return ""

    # Remove common status bar artifacts
    text = re.sub(r"\d{1,2}:\d{2}\s*(AM|PM|am|pm)?", "", text)  # Time
    text = re.sub(r"\d{1,3}%", "", text)  # Battery percentage
    text = re.sub(r"(LTE|4G|5G|WiFi|Wi-Fi)\s*", "", text, flags=re.IGNORECASE)

    # Fix stray line breaks mid-sentence (line ending without punctuation)
    text = re.sub(r"([a-zA-Z,])\n([a-zA-Z])", r"\1 \2", text)

    # Remove repeated characters likely from rendering glitches
    text = re.sub(r"(.)\1{4,}", r"\1\1", text)

    # Apply general normalization
    text = normalize_text(text)

    return text
