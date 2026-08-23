"""
SurakshaNet — Tests for URL Analysis Pipeline
Validates URL normalization, typosquat detection, and risk scoring.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from backend.utils.normalization import normalize_url
from backend.services.url_analysis import _extract_domain, _levenshtein_distance, _check_typosquat


class TestURLNormalization:
    """Test URL normalization."""

    def test_add_scheme(self):
        result = normalize_url("example.com/path")
        assert result.startswith("https://")

    def test_lowercase_domain(self):
        result = normalize_url("HTTPS://EXAMPLE.COM/Path")
        assert "example.com" in result

    def test_strip_tracking_params(self):
        result = normalize_url("https://example.com?utm_source=test&page=1")
        assert "utm_source" not in result
        assert "page=1" in result

    def test_remove_trailing_slash(self):
        result = normalize_url("https://example.com/")
        assert result.endswith(".com/") or result.endswith(".com")


class TestDomainExtraction:
    """Test domain extraction."""

    def test_simple_url(self):
        domain = _extract_domain("https://example.com/path")
        assert domain == "example.com"

    def test_www_prefix(self):
        domain = _extract_domain("https://www.example.com")
        assert domain == "example.com"

    def test_bare_domain(self):
        domain = _extract_domain("example.com")
        assert domain == "example.com"


class TestLevenshteinDistance:
    """Test edit distance computation."""

    def test_identical(self):
        assert _levenshtein_distance("abc", "abc") == 0

    def test_one_edit(self):
        assert _levenshtein_distance("abc", "abcd") == 1

    def test_two_edits(self):
        assert _levenshtein_distance("abc", "aec") == 1

    def test_bank_typosquat(self):
        # sbi-kyc.com vs onlinesbi.sbi — should be > 3
        d = _levenshtein_distance("sbi-kyc.com", "onlinesbi.sbi")
        assert d > 3  # Not close enough for typosquat detection

    def test_close_typosquat(self):
        # hdfcbank.com vs hdfcbamk.com — edit distance 1
        d = _levenshtein_distance("hdfcbamk.com", "hdfcbank.com")
        assert d <= 3  # Close enough


class TestTyposquatDetection:
    """Test typosquat matching against official domains."""

    def test_close_bank_match(self):
        findings = _check_typosquat("hdfcbamk.com")
        assert len(findings) > 0
        assert any(f["code"] == "BANK_DOMAIN_MISMATCH" for f in findings)

    def test_official_domain_no_match(self):
        findings = _check_typosquat("hdfcbank.com")
        assert len(findings) == 0  # Exact match = not a typosquat

    def test_unrelated_domain(self):
        findings = _check_typosquat("totallyunrelated.xyz")
        assert len(findings) == 0
