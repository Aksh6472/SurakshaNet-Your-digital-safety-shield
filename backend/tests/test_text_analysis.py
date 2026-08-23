"""
SurakshaNet — Tests for Text Analysis Pipeline
Validates normalization, language detection, red-flag validation, and scoring.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from backend.utils.normalization import normalize_text, extract_urls, clean_ocr_text
from backend.utils.language import detect_language
from backend.utils.hashing import sha256_hash
from backend.data.red_flag_codes import is_valid_code, ALL_CODES


class TestNormalization:
    """Test text normalization functions."""

    def test_collapse_whitespace(self):
        result = normalize_text("hello    world")
        assert "    " not in result
        assert "hello world" == result

    def test_reduce_punctuation(self):
        result = normalize_text("URGENT!!!!!!")
        assert result == "URGENT!!"

    def test_preserve_meaning(self):
        result = normalize_text("Your KYC has expired. Update now.")
        assert "KYC" in result
        assert "expired" in result

    def test_empty_input(self):
        assert normalize_text("") == ""
        assert normalize_text("   ") == ""

    def test_unicode_normalization(self):
        # Should handle Unicode without crashing
        result = normalize_text("₹500 तुरंत भेजें")
        assert "₹500" in result


class TestURLExtraction:
    """Test URL extraction from messages."""

    def test_extract_http_url(self):
        urls = extract_urls("Visit https://example.com for details")
        assert any("example.com" in u for u in urls)

    def test_extract_multiple_urls(self):
        urls = extract_urls("Go to https://a.com or https://b.com")
        assert len(urls) >= 2

    def test_no_urls(self):
        urls = extract_urls("This is a plain text message")
        assert len(urls) == 0


class TestLanguageDetection:
    """Test language detection."""

    def test_english_text(self):
        lang, conf = detect_language("Your account has been suspended")
        assert lang == "en"

    def test_hindi_text(self):
        lang, conf = detect_language("आपका खाता अवरुद्ध कर दिया गया है")
        assert lang == "hi"

    def test_hinglish_text(self):
        lang, conf = detect_language("bhai ye paisa mat bhejo karo")
        assert lang == "hi"

    def test_tamil_text(self):
        lang, conf = detect_language("உங்கள் கணக்கு தடுக்கப்பட்டுள்ளது")
        assert lang == "ta"

    def test_language_hint(self):
        lang, conf = detect_language("some text", hint="te")
        assert lang == "te"

    def test_empty_text(self):
        lang, conf = detect_language("")
        assert lang == "en"


class TestRedFlagCodes:
    """Test red-flag code validation."""

    def test_valid_codes(self):
        assert is_valid_code("URGENCY_LANGUAGE")
        assert is_valid_code("OTP_FRAUD")
        assert is_valid_code("DEEPFAKE_ARTIFACT")

    def test_invalid_codes(self):
        assert not is_valid_code("INVENTED_CODE")
        assert not is_valid_code("")
        assert not is_valid_code("urgency_language")  # Case-sensitive

    def test_all_codes_nonempty(self):
        assert len(ALL_CODES) > 10  # We should have at least 10 codes


class TestHashing:
    """Test content hashing."""

    def test_sha256_deterministic(self):
        h1 = sha256_hash("test content")
        h2 = sha256_hash("test content")
        assert h1 == h2

    def test_sha256_different_content(self):
        h1 = sha256_hash("content A")
        h2 = sha256_hash("content B")
        assert h1 != h2


class TestOCRCleaning:
    """Test OCR text cleaning."""

    def test_remove_time(self):
        result = clean_ocr_text("10:30 AM Your account is suspended")
        assert "10:30" not in result
        assert "suspended" in result

    def test_remove_battery(self):
        result = clean_ocr_text("85% battery Your OTP is 1234")
        assert "85%" not in result
        assert "OTP" in result
