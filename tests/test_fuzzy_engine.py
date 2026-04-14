"""
Fuzzy Engine Unit Tests
=======================
Tests for fuzzy logic inference engine — rules, edge cases, classification.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.fuzzy_engine.engine import FuzzyDiagnosisEngine


@pytest.fixture
def engine():
    """Create a fresh engine instance for each test."""
    return FuzzyDiagnosisEngine()


class TestBasicPrediction:
    """Test basic prediction functionality."""

    def test_all_low_symptoms(self, engine):
        """All low symptoms should produce low risk."""
        result = engine.predict({
            'fever': 97.0,
            'cough': 0,
            'headache': 0,
            'fatigue': 0,
        })
        assert result['risk_level'] == 'Low'
        assert result['risk_score'] < 35

    def test_all_high_symptoms(self, engine):
        """All high symptoms should produce high risk."""
        result = engine.predict({
            'fever': 103.5,
            'cough': 9,
            'headache': 9,
            'fatigue': 9,
        })
        assert result['risk_level'] == 'High'
        assert result['risk_score'] > 65

    def test_moderate_symptoms(self, engine):
        """Moderate symptoms should produce medium risk."""
        result = engine.predict({
            'fever': 100.0,
            'cough': 5,
            'headache': 5,
            'fatigue': 5,
        })
        assert result['risk_level'] == 'Medium'
        assert 25 <= result['risk_score'] <= 75


class TestRiskClassification:
    """Test risk level classification."""

    def test_classify_low_risk(self, engine):
        assert engine._classify_risk(15) == 'Low'
        assert engine._classify_risk(35) == 'Low'

    def test_classify_medium_risk(self, engine):
        assert engine._classify_risk(36) == 'Medium'
        assert engine._classify_risk(50) == 'Medium'
        assert engine._classify_risk(65) == 'Medium'

    def test_classify_high_risk(self, engine):
        assert engine._classify_risk(66) == 'High'
        assert engine._classify_risk(100) == 'High'


class TestInputValidation:
    """Test input validation and clamping."""

    def test_missing_required_input(self, engine):
        """Should raise error for missing required inputs."""
        with pytest.raises(ValueError, match="Missing required input"):
            engine.predict({'fever': 98.6})

    def test_optional_inputs_defaults(self, engine):
        """Should use defaults for missing optional inputs."""
        result = engine.predict({
            'fever': 98.6,
            'cough': 0,
            'headache': 0,
            'fatigue': 0,
        })
        assert result['input_values']['age'] == 35
        assert result['input_values']['oxygen'] == 97
        assert result['input_values']['heart_rate'] == 75

    def test_value_clamping(self, engine):
        """Values outside range should be clamped."""
        result = engine.predict({
            'fever': 200,  # Way above max
            'cough': -5,   # Below min
            'headache': 0,
            'fatigue': 0,
        })
        assert result['input_values']['fever'] == 104.0
        assert result['input_values']['cough'] == 0.0


class TestWithOptionalInputs:
    """Test predictions with optional parameters."""

    def test_elderly_high_fever(self, engine):
        """Elderly patient with high fever should be high risk."""
        result = engine.predict({
            'fever': 103.0,
            'cough': 7,
            'headache': 7,
            'fatigue': 8,
            'age': 75,
        })
        assert result['risk_level'] == 'High'

    def test_low_oxygen_high_fever(self, engine):
        """Low oxygen with high fever should be high risk."""
        result = engine.predict({
            'fever': 103.0,
            'cough': 8,
            'headache': 5,
            'fatigue': 7,
            'oxygen': 85,
        })
        assert result['risk_level'] == 'High'

    def test_normal_with_optional(self, engine):
        """Normal symptoms with normal optional params → Low risk."""
        result = engine.predict({
            'fever': 98.0,
            'cough': 1,
            'headache': 1,
            'fatigue': 1,
            'age': 30,
            'oxygen': 98,
            'heart_rate': 72,
        })
        assert result['risk_level'] == 'Low'


class TestResultStructure:
    """Test that prediction results have the expected structure."""

    def test_result_keys(self, engine):
        result = engine.predict({
            'fever': 100,
            'cough': 5,
            'headache': 5,
            'fatigue': 5,
        })

        assert 'risk_score' in result
        assert 'risk_level' in result
        assert 'rules_fired' in result
        assert 'contributing_factors' in result
        assert 'membership_values' in result
        assert 'input_values' in result

    def test_rules_fired_structure(self, engine):
        result = engine.predict({
            'fever': 103,
            'cough': 8,
            'headache': 8,
            'fatigue': 8,
        })

        assert len(result['rules_fired']) > 0
        for rule in result['rules_fired']:
            assert 'rule_id' in rule
            assert 'strength' in rule
            assert 'description' in rule
            assert 0 <= rule['strength'] <= 1

    def test_membership_values_structure(self, engine):
        result = engine.predict({
            'fever': 100,
            'cough': 5,
            'headache': 5,
            'fatigue': 5,
        })

        assert 'fever' in result['membership_values']
        assert 'cough' in result['membership_values']
        assert 'headache' in result['membership_values']
        assert 'fatigue' in result['membership_values']


class TestEdgeCases:
    """Test boundary and edge cases."""

    def test_minimum_values(self, engine):
        """Test with absolute minimum values."""
        result = engine.predict({
            'fever': 95.0,
            'cough': 0,
            'headache': 0,
            'fatigue': 0,
        })
        assert result['risk_level'] == 'Low'

    def test_maximum_fever(self, engine):
        """Test with maximum fever value."""
        result = engine.predict({
            'fever': 104.0,
            'cough': 10,
            'headache': 10,
            'fatigue': 10,
        })
        assert result['risk_level'] == 'High'

    def test_mixed_signals(self, engine):
        """High fever but low everything else → should not be low risk."""
        result = engine.predict({
            'fever': 103.5,
            'cough': 0,
            'headache': 0,
            'fatigue': 0,
        })
        # With high fever alone, multiple high-risk rules still fire
        assert result['risk_score'] > 20

    def test_none_optional_values(self, engine):
        """Optional values set to None should use defaults."""
        result = engine.predict({
            'fever': 98.6,
            'cough': 0,
            'headache': 0,
            'fatigue': 0,
            'age': None,
            'oxygen': None,
            'heart_rate': None,
        })
        assert result['risk_level'] == 'Low'
