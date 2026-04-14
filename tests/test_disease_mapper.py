"""
Disease Mapper Unit Tests
=========================
Tests for risk-to-disease mapping and explanation generation.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.fuzzy_engine.disease_mapper import map_risk_to_disease, DISEASE_MAP


class TestDiseaseMapping:
    """Test risk score to disease mapping."""

    def test_low_risk_mapping(self):
        result = map_risk_to_disease(20, 'Low', [])
        assert result['severity_label'] == 'Low Risk'
        assert result['urgency'] == 'Routine'
        assert result['color'] == '#10b981'
        assert len(result['diseases']) > 0
        assert result['diseases'][0]['name'] == 'Common Cold'

    def test_medium_risk_mapping(self):
        result = map_risk_to_disease(50, 'Medium', [])
        assert result['severity_label'] == 'Medium Risk'
        assert result['urgency'] == 'Soon'
        assert result['color'] == '#f59e0b'
        assert result['diseases'][0]['name'] == 'Influenza (Flu)'

    def test_high_risk_mapping(self):
        result = map_risk_to_disease(85, 'High', [])
        assert result['severity_label'] == 'High Risk'
        assert result['urgency'] == 'Immediate'
        assert result['color'] == '#ef4444'
        assert 'COVID' in result['diseases'][0]['name'] or 'Severe' in result['diseases'][0]['name']


class TestExplanation:
    """Test explanation generation."""

    def test_explanation_contains_score(self):
        result = map_risk_to_disease(42.5, 'Medium', [])
        assert '42.5' in result['explanation']

    def test_explanation_with_factors(self):
        factors = [
            {'symptom': 'Fever', 'variable': 'fever', 'contribution': 0.8, 'input_value': 103},
            {'symptom': 'Cough', 'variable': 'cough', 'contribution': 0.5, 'input_value': 7},
        ]
        result = map_risk_to_disease(75, 'High', factors)
        assert 'Fever' in result['explanation']
        assert 'contributing factors' in result['explanation'].lower()

    def test_explanation_has_disclaimer(self):
        result = map_risk_to_disease(50, 'Medium', [])
        assert 'DISCLAIMER' in result['explanation']

    def test_low_risk_advice_tone(self):
        result = map_risk_to_disease(15, 'Low', [])
        assert 'rest' in result['advice'].lower()

    def test_high_risk_advice_urgency(self):
        result = map_risk_to_disease(85, 'High', [])
        assert 'IMMEDIATE' in result['advice'] or 'emergency' in result['advice'].lower()


class TestDiseaseMapStructure:
    """Test the structure of the disease mapping database."""

    def test_all_risk_levels_present(self):
        assert 'Low' in DISEASE_MAP
        assert 'Medium' in DISEASE_MAP
        assert 'High' in DISEASE_MAP

    def test_each_level_has_required_fields(self):
        for level, data in DISEASE_MAP.items():
            assert 'diseases' in data
            assert 'severity_label' in data
            assert 'color' in data
            assert 'advice' in data
            assert 'urgency' in data
            assert len(data['diseases']) > 0

    def test_each_disease_has_required_fields(self):
        for level, data in DISEASE_MAP.items():
            for disease in data['diseases']:
                assert 'name' in disease
                assert 'probability' in disease
                assert 'description' in disease
