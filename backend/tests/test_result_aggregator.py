"""
SurakshaNet — Tests for Result Aggregator and Response Composer
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pytest
from backend.services.result_aggregator import classify_verdict, aggregate_results
from backend.data.recommendation_map import get_recommended_action


class TestVerdictClassification:
    """Test risk score to verdict mapping."""

    def test_low(self):
        assert classify_verdict(0) == "Low"
        assert classify_verdict(25) == "Low"

    def test_medium(self):
        assert classify_verdict(26) == "Medium"
        assert classify_verdict(50) == "Medium"

    def test_high(self):
        assert classify_verdict(51) == "High"
        assert classify_verdict(75) == "High"

    def test_critical(self):
        assert classify_verdict(76) == "Critical"
        assert classify_verdict(100) == "Critical"


class TestAggregation:
    """Test result aggregation."""

    def test_empty_results(self):
        result = aggregate_results([])
        assert result["risk_score"] == 0
        assert result["verdict"] == "Low"

    def test_single_result(self):
        result = aggregate_results([{
            "risk_score": 72,
            "red_flags": [{"code": "OTP_FRAUD", "confidence": 0.85, "detail": None}],
            "content_hash": "abc",
            "language": "en",
            "embedded_urls": [],
            "is_partial": False,
            "pipeline": "text"
        }])
        assert result["risk_score"] == 72
        assert result["verdict"] == "High"

    def test_multi_pipeline_dedup(self):
        result = aggregate_results([
            {
                "risk_score": 60,
                "red_flags": [
                    {"code": "URGENCY_LANGUAGE", "confidence": 0.80, "detail": None},
                    {"code": "OTP_FRAUD", "confidence": 0.90, "detail": None},
                ],
                "content_hash": "abc",
                "language": "hi",
                "embedded_urls": [],
                "is_partial": False,
                "pipeline": "text"
            },
            {
                "risk_score": 40,
                "red_flags": [
                    {"code": "URGENCY_LANGUAGE", "confidence": 0.70, "detail": None},  # Duplicate, lower confidence
                ],
                "content_hash": "def",
                "language": "en",
                "embedded_urls": [],
                "is_partial": False,
                "pipeline": "url"
            }
        ])
        # URGENCY_LANGUAGE should keep the higher confidence (0.80)
        urgency = next(f for f in result["red_flags"] if f["code"] == "URGENCY_LANGUAGE")
        assert urgency["confidence"] == 0.80


class TestRecommendationMapping:
    """Test recommendation action selection."""

    def test_otp_fraud(self):
        action = get_recommended_action(["OTP_FRAUD"])
        assert action == "never_share_otp"

    def test_safe_browsing_priority(self):
        # SAFE_BROWSING should take priority over OTP
        action = get_recommended_action(["OTP_FRAUD", "SAFE_BROWSING_MALICIOUS"])
        assert action == "do_not_click"

    def test_empty_flags(self):
        action = get_recommended_action([])
        assert action == "no_action_needed"

    def test_deepfake(self):
        action = get_recommended_action(["DEEPFAKE_ARTIFACT", "LIGHTING_INCONSISTENCY"])
        assert action == "exercise_caution"
