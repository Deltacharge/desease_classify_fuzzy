"""
Fuzzy Inference Engine
======================
Wraps scikit-fuzzy ControlSystem to provide disease risk prediction
with explainability (which rules fired, activation strengths, contributing factors).
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

from .variables import create_all_variables
from .rules import create_rules, get_rule_descriptions


class FuzzyDiagnosisEngine:
    """
    Main fuzzy inference engine for disease risk prediction.

    Uses Mamdani inference with centroid defuzzification.
    Accepts symptom inputs and returns risk score with explanation.
    """

    # Default values for optional inputs (neutral/normal values)
    DEFAULTS = {
        'age': 35,
        'oxygen': 97,
        'heart_rate': 75,
    }

    REQUIRED_INPUTS = ['fever', 'cough', 'headache', 'fatigue']
    OPTIONAL_INPUTS = ['age', 'oxygen', 'heart_rate']
    ALL_INPUTS = REQUIRED_INPUTS + OPTIONAL_INPUTS

    def __init__(self):
        """Initialize the fuzzy inference engine."""
        self.variables = create_all_variables()
        self.rules = create_rules(self.variables)
        self.rule_descriptions = get_rule_descriptions()

        # Build the control system
        self.control_system = ctrl.ControlSystem(self.rules)
        self.simulation = ctrl.ControlSystemSimulation(self.control_system)

    def predict(self, symptoms: dict) -> dict:
        """
        Run fuzzy inference on patient symptoms.

        Args:
            symptoms: dict with keys:
                - fever (float): 95-104 °F (required)
                - cough (float): 0-10 scale (required)
                - headache (float): 0-10 scale (required)
                - fatigue (float): 0-10 scale (required)
                - age (float): 0-100 years (optional, default 35)
                - oxygen (float): 80-100 % (optional, default 97)
                - heart_rate (float): 40-200 bpm (optional, default 75)

        Returns:
            dict with keys:
                - risk_score (float): 0-100 numeric risk score
                - risk_level (str): 'Low', 'Medium', or 'High'
                - rules_fired (list): rules that activated with strengths
                - contributing_factors (list): ranked symptom contributions
                - membership_values (dict): fuzzy membership values per input
        """
        # Validate required inputs
        for key in self.REQUIRED_INPUTS:
            if key not in symptoms:
                raise ValueError(f"Missing required input: {key}")

        # Clamp and set inputs
        input_values = {}
        for key in self.ALL_INPUTS:
            if key in symptoms and symptoms[key] is not None:
                input_values[key] = float(symptoms[key])
            elif key in self.DEFAULTS:
                input_values[key] = self.DEFAULTS[key]

        # Clamp values to valid ranges
        ranges = {
            'fever': (95.0, 104.0),
            'cough': (0.0, 10.0),
            'headache': (0.0, 10.0),
            'fatigue': (0.0, 10.0),
            'age': (0.0, 100.0),
            'oxygen': (80.0, 100.0),
            'heart_rate': (40.0, 200.0),
        }

        for key, (lo, hi) in ranges.items():
            if key in input_values:
                input_values[key] = max(lo, min(hi, input_values[key]))

        # Create a fresh simulation for each prediction to avoid state issues
        sim = ctrl.ControlSystemSimulation(self.control_system)

        # Set inputs
        for key, value in input_values.items():
            sim.input[key] = value

        # Compute
        sim.compute()

        risk_score = float(sim.output['risk'])

        # Determine risk level
        risk_level = self._classify_risk(risk_score)

        # Calculate membership values for each input
        membership_values = self._compute_memberships(input_values)

        # Determine which rules fired and their strengths
        rules_fired = self._analyze_rules(input_values, membership_values)

        # Determine contributing factors
        contributing_factors = self._rank_contributions(input_values, membership_values)

        return {
            'risk_score': round(risk_score, 2),
            'risk_level': risk_level,
            'rules_fired': rules_fired,
            'contributing_factors': contributing_factors,
            'membership_values': membership_values,
            'input_values': input_values,
        }

    def _classify_risk(self, score: float) -> str:
        """Classify numeric risk score into severity level."""
        if score <= 35:
            return 'Low'
        elif score <= 65:
            return 'Medium'
        else:
            return 'High'

    def _compute_memberships(self, inputs: dict) -> dict:
        """Compute fuzzy membership values for each input variable."""
        memberships = {}

        variable_terms = {
            'fever': ['low', 'moderate', 'high'],
            'cough': ['none', 'mild', 'severe'],
            'headache': ['low', 'medium', 'high'],
            'fatigue': ['low', 'medium', 'high'],
            'age': ['young', 'middle', 'old'],
            'oxygen': ['low', 'normal', 'high'],
            'heart_rate': ['low', 'normal', 'high'],
        }

        for var_name, terms in variable_terms.items():
            if var_name in inputs:
                var = self.variables[var_name]
                memberships[var_name] = {}
                for term in terms:
                    mf = var[term].mf
                    val = float(fuzz.interp_membership(var.universe, mf, inputs[var_name]))
                    memberships[var_name][term] = round(val, 4)

        return memberships

    def _analyze_rules(self, inputs: dict, memberships: dict) -> list:
        """
        Analyze which rules fired and estimate their activation strengths.
        Uses the minimum of antecedent membership values (AND = min).
        """
        fired_rules = []

        rule_antecedents = {
            'R1': [('fever', 'low'), ('cough', 'none'), ('headache', 'low'), ('fatigue', 'low')],
            'R2': [('fever', 'low'), ('cough', 'none')],
            'R3': [('fever', 'low'), ('headache', 'low')],
            'R4': [('age', 'young'), ('fatigue', 'low'), ('fever', 'low')],
            'R5': [('oxygen', 'high'), ('fever', 'low'), ('cough', 'none')],
            'R6': [('heart_rate', 'normal'), ('fever', 'low'), ('fatigue', 'low')],
            'R7': [('cough', 'mild'), ('fever', 'low'), ('headache', 'low'), ('fatigue', 'low')],
            'R8': [('fever', 'moderate'), ('cough', 'mild')],
            'R9': [('fatigue', 'high'), ('headache', 'medium')],
            'R10': [('fever', 'moderate'), ('headache', 'medium')],
            'R11': [('fatigue', 'medium'), ('cough', 'mild')],
            'R12': [('age', 'middle'), ('fever', 'moderate'), ('fatigue', 'medium')],
            'R13': [('oxygen', 'normal'), ('fever', 'moderate'), ('cough', 'mild')],
            'R14': [('headache', 'medium'), ('fatigue', 'medium')],
            'R15': [('cough', 'mild'), ('fever', 'moderate'), ('fatigue', 'low')],
            'R16': [('fever', 'low'), ('headache', 'high')],
            'R17': [('fever', 'high'), ('cough', 'severe')],
            'R18': [('fever', 'high'), ('fatigue', 'high')],
            'R19': [('fever', 'high'), ('headache', 'high')],
            'R20': [('oxygen', 'low'), ('fever', 'high')],
            'R21': [('age', 'old'), ('fatigue', 'high'), ('fever', 'high')],
            'R22': [('heart_rate', 'high'), ('fever', 'high')],
            'R23': [('cough', 'severe'), ('fatigue', 'high'), ('headache', 'high')],
            'R24': [('oxygen', 'low'), ('cough', 'severe')],
            'R25': [('fever', 'high'), ('cough', 'severe'), ('headache', 'high'), ('fatigue', 'high')],
        }

        for rule_id, antecedents in rule_antecedents.items():
            strength_values = []
            for var_name, term in antecedents:
                if var_name in memberships and term in memberships[var_name]:
                    strength_values.append(memberships[var_name][term])
                else:
                    strength_values.append(0.0)

            # AND operation = minimum
            strength = min(strength_values) if strength_values else 0.0

            if strength > 0.01:  # Only include rules with meaningful activation
                fired_rules.append({
                    'rule_id': rule_id,
                    'strength': round(strength, 4),
                    'description': self.rule_descriptions.get(rule_id, ''),
                })

        # Sort by strength descending
        fired_rules.sort(key=lambda r: r['strength'], reverse=True)
        return fired_rules

    def _rank_contributions(self, inputs: dict, memberships: dict) -> list:
        """
        Rank symptoms by how much they contribute to the risk.
        Higher membership in 'high/severe' terms = higher contribution.
        """
        high_terms = {
            'fever': 'high',
            'cough': 'severe',
            'headache': 'high',
            'fatigue': 'high',
            'age': 'old',
            'oxygen': 'low',       # Inverted: low oxygen = high contribution
            'heart_rate': 'high',
        }

        labels = {
            'fever': 'Fever',
            'cough': 'Cough',
            'headache': 'Headache',
            'fatigue': 'Fatigue',
            'age': 'Age',
            'oxygen': 'Low Oxygen',
            'heart_rate': 'Heart Rate',
        }

        contributions = []
        for var_name, high_term in high_terms.items():
            if var_name in memberships and high_term in memberships[var_name]:
                value = memberships[var_name][high_term]
                contributions.append({
                    'symptom': labels.get(var_name, var_name),
                    'variable': var_name,
                    'contribution': round(value, 4),
                    'input_value': inputs.get(var_name),
                })

        contributions.sort(key=lambda c: c['contribution'], reverse=True)
        return contributions


# Singleton instance for reuse
_engine_instance = None


def get_engine() -> FuzzyDiagnosisEngine:
    """Get or create the singleton fuzzy engine instance."""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = FuzzyDiagnosisEngine()
    return _engine_instance
