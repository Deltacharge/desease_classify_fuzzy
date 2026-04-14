"""
Fuzzy Logic Variable Definitions
================================
Defines all fuzzy input/output variables with their universes of discourse
and membership functions (triangular & trapezoidal).
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


def create_fever_variable():
    """
    Fever (°F): Universe 95–104
    - Low:      trapezoidal [95, 95, 97, 99]
    - Moderate: triangular  [97, 99.5, 102]
    - High:     trapezoidal [100, 102, 104, 104]
    """
    fever = ctrl.Antecedent(np.arange(95, 104.1, 0.1), 'fever')
    fever['low'] = fuzz.trapmf(fever.universe, [95, 95, 97, 99])
    fever['moderate'] = fuzz.trimf(fever.universe, [97, 99.5, 102])
    fever['high'] = fuzz.trapmf(fever.universe, [100, 102, 104, 104])
    return fever


def create_cough_variable():
    """
    Cough: Universe 0–10
    - None:   trapezoidal [0, 0, 1, 3]
    - Mild:   triangular  [1, 4, 7]
    - Severe: trapezoidal [5, 7, 10, 10]
    """
    cough = ctrl.Antecedent(np.arange(0, 10.1, 0.1), 'cough')
    cough['none'] = fuzz.trapmf(cough.universe, [0, 0, 1, 3])
    cough['mild'] = fuzz.trimf(cough.universe, [1, 4, 7])
    cough['severe'] = fuzz.trapmf(cough.universe, [5, 7, 10, 10])
    return cough


def create_headache_variable():
    """
    Headache: Universe 0–10
    - Low:    trapezoidal [0, 0, 1, 4]
    - Medium: triangular  [2, 5, 8]
    - High:   trapezoidal [6, 8, 10, 10]
    """
    headache = ctrl.Antecedent(np.arange(0, 10.1, 0.1), 'headache')
    headache['low'] = fuzz.trapmf(headache.universe, [0, 0, 1, 4])
    headache['medium'] = fuzz.trimf(headache.universe, [2, 5, 8])
    headache['high'] = fuzz.trapmf(headache.universe, [6, 8, 10, 10])
    return headache


def create_fatigue_variable():
    """
    Fatigue: Universe 0–10
    - Low:    trapezoidal [0, 0, 1, 4]
    - Medium: triangular  [2, 5, 8]
    - High:   trapezoidal [6, 8, 10, 10]
    """
    fatigue = ctrl.Antecedent(np.arange(0, 10.1, 0.1), 'fatigue')
    fatigue['low'] = fuzz.trapmf(fatigue.universe, [0, 0, 1, 4])
    fatigue['medium'] = fuzz.trimf(fatigue.universe, [2, 5, 8])
    fatigue['high'] = fuzz.trapmf(fatigue.universe, [6, 8, 10, 10])
    return fatigue


def create_age_variable():
    """
    Age: Universe 0–100
    - Young:  trapezoidal [0, 0, 20, 35]
    - Middle: trapezoidal [25, 35, 55, 65]
    - Old:    trapezoidal [55, 65, 100, 100]
    """
    age = ctrl.Antecedent(np.arange(0, 101, 1), 'age')
    age['young'] = fuzz.trapmf(age.universe, [0, 0, 20, 35])
    age['middle'] = fuzz.trapmf(age.universe, [25, 35, 55, 65])
    age['old'] = fuzz.trapmf(age.universe, [55, 65, 100, 100])
    return age


def create_oxygen_variable():
    """
    Oxygen Level (%): Universe 80–100
    - Low:    trapezoidal [80, 80, 88, 93]
    - Normal: triangular  [90, 95, 98]
    - High:   trapezoidal [96, 98, 100, 100]
    """
    oxygen = ctrl.Antecedent(np.arange(80, 100.1, 0.1), 'oxygen')
    oxygen['low'] = fuzz.trapmf(oxygen.universe, [80, 80, 88, 93])
    oxygen['normal'] = fuzz.trimf(oxygen.universe, [90, 95, 98])
    oxygen['high'] = fuzz.trapmf(oxygen.universe, [96, 98, 100, 100])
    return oxygen


def create_heart_rate_variable():
    """
    Heart Rate (bpm): Universe 40–200
    - Low:    trapezoidal [40, 40, 55, 70]
    - Normal: trapezoidal [60, 70, 90, 100]
    - High:   trapezoidal [90, 110, 200, 200]
    """
    heart_rate = ctrl.Antecedent(np.arange(40, 201, 1), 'heart_rate')
    heart_rate['low'] = fuzz.trapmf(heart_rate.universe, [40, 40, 55, 70])
    heart_rate['normal'] = fuzz.trapmf(heart_rate.universe, [60, 70, 90, 100])
    heart_rate['high'] = fuzz.trapmf(heart_rate.universe, [90, 110, 200, 200])
    return heart_rate


def create_risk_variable():
    """
    Risk (output): Universe 0–100
    - Low:    trapezoidal [0, 0, 20, 40]
    - Medium: triangular  [25, 50, 75]
    - High:   trapezoidal [60, 80, 100, 100]
    """
    risk = ctrl.Consequent(np.arange(0, 101, 1), 'risk')
    risk['low'] = fuzz.trapmf(risk.universe, [0, 0, 20, 40])
    risk['medium'] = fuzz.trimf(risk.universe, [25, 50, 75])
    risk['high'] = fuzz.trapmf(risk.universe, [60, 80, 100, 100])
    risk.defuzzify_method = 'centroid'
    return risk


def create_all_variables():
    """Create and return all fuzzy variables as a dictionary."""
    return {
        'fever': create_fever_variable(),
        'cough': create_cough_variable(),
        'headache': create_headache_variable(),
        'fatigue': create_fatigue_variable(),
        'age': create_age_variable(),
        'oxygen': create_oxygen_variable(),
        'heart_rate': create_heart_rate_variable(),
        'risk': create_risk_variable(),
    }
