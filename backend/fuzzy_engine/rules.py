"""
Fuzzy Rule Base
===============
25 expert rules for disease risk assessment using Mamdani inference.
Rules are organized by severity category for clarity.
"""

from skfuzzy import control as ctrl


def create_rules(variables):
    """
    Create 25 expert fuzzy rules for disease risk assessment.

    Args:
        variables: dict of fuzzy variables from variables.create_all_variables()

    Returns:
        list of ctrl.Rule objects
    """
    fever = variables['fever']
    cough = variables['cough']
    headache = variables['headache']
    fatigue = variables['fatigue']
    age = variables['age']
    oxygen = variables['oxygen']
    heart_rate = variables['heart_rate']
    risk = variables['risk']

    rules = []

    # =========================================================================
    # LOW RISK RULES (Rules 1-7)
    # =========================================================================

    # Rule 1: All primary symptoms low → Low risk
    rules.append(ctrl.Rule(
        fever['low'] & cough['none'] & headache['low'] & fatigue['low'],
        risk['low'],
        label='R1: All symptoms low → Low risk'
    ))

    # Rule 2: Low fever with no cough → Low risk
    rules.append(ctrl.Rule(
        fever['low'] & cough['none'],
        risk['low'],
        label='R2: Low fever, no cough → Low risk'
    ))

    # Rule 3: Low fever with low headache → Low risk
    rules.append(ctrl.Rule(
        fever['low'] & headache['low'],
        risk['low'],
        label='R3: Low fever, low headache → Low risk'
    ))

    # Rule 4: Young age with low fatigue → Low risk
    rules.append(ctrl.Rule(
        age['young'] & fatigue['low'] & fever['low'],
        risk['low'],
        label='R4: Young, low fatigue, low fever → Low risk'
    ))

    # Rule 5: Normal oxygen with low fever → Low risk
    rules.append(ctrl.Rule(
        oxygen['high'] & fever['low'] & cough['none'],
        risk['low'],
        label='R5: High oxygen, low fever, no cough → Low risk'
    ))

    # Rule 6: Normal heart rate with no symptoms → Low risk
    rules.append(ctrl.Rule(
        heart_rate['normal'] & fever['low'] & fatigue['low'],
        risk['low'],
        label='R6: Normal heart rate, low fever, low fatigue → Low risk'
    ))

    # Rule 7: Mild cough only, everything else low → Low risk
    rules.append(ctrl.Rule(
        cough['mild'] & fever['low'] & headache['low'] & fatigue['low'],
        risk['low'],
        label='R7: Mild cough only, all else low → Low risk'
    ))

    # =========================================================================
    # MEDIUM RISK RULES (Rules 8-16)
    # =========================================================================

    # Rule 8: Moderate fever with mild cough → Medium risk
    rules.append(ctrl.Rule(
        fever['moderate'] & cough['mild'],
        risk['medium'],
        label='R8: Moderate fever, mild cough → Medium risk'
    ))

    # Rule 9: High fatigue with medium headache → Medium risk
    rules.append(ctrl.Rule(
        fatigue['high'] & headache['medium'],
        risk['medium'],
        label='R9: High fatigue, medium headache → Medium risk'
    ))

    # Rule 10: Moderate fever with medium headache → Medium risk
    rules.append(ctrl.Rule(
        fever['moderate'] & headache['medium'],
        risk['medium'],
        label='R10: Moderate fever, medium headache → Medium risk'
    ))

    # Rule 11: Medium fatigue with mild cough → Medium risk
    rules.append(ctrl.Rule(
        fatigue['medium'] & cough['mild'],
        risk['medium'],
        label='R11: Medium fatigue, mild cough → Medium risk'
    ))

    # Rule 12: Middle-aged with moderate fever → Medium risk
    rules.append(ctrl.Rule(
        age['middle'] & fever['moderate'] & fatigue['medium'],
        risk['medium'],
        label='R12: Middle-aged, moderate fever, medium fatigue → Medium risk'
    ))

    # Rule 13: Normal oxygen with moderate fever and mild cough → Medium risk
    rules.append(ctrl.Rule(
        oxygen['normal'] & fever['moderate'] & cough['mild'],
        risk['medium'],
        label='R13: Normal oxygen, moderate fever, mild cough → Medium risk'
    ))

    # Rule 14: Medium headache with medium fatigue → Medium risk
    rules.append(ctrl.Rule(
        headache['medium'] & fatigue['medium'],
        risk['medium'],
        label='R14: Medium headache, medium fatigue → Medium risk'
    ))

    # Rule 15: Mild cough with moderate fever and low fatigue → Medium risk
    rules.append(ctrl.Rule(
        cough['mild'] & fever['moderate'] & fatigue['low'],
        risk['medium'],
        label='R15: Mild cough, moderate fever, low fatigue → Medium risk'
    ))

    # Rule 16: Low fever with high headache → Medium risk
    rules.append(ctrl.Rule(
        fever['low'] & headache['high'],
        risk['medium'],
        label='R16: Low fever, high headache → Medium risk'
    ))

    # =========================================================================
    # HIGH RISK RULES (Rules 17-25)
    # =========================================================================

    # Rule 17: High fever with severe cough → High risk
    rules.append(ctrl.Rule(
        fever['high'] & cough['severe'],
        risk['high'],
        label='R17: High fever, severe cough → High risk'
    ))

    # Rule 18: High fever with high fatigue → High risk
    rules.append(ctrl.Rule(
        fever['high'] & fatigue['high'],
        risk['high'],
        label='R18: High fever, high fatigue → High risk'
    ))

    # Rule 19: High fever with high headache → High risk
    rules.append(ctrl.Rule(
        fever['high'] & headache['high'],
        risk['high'],
        label='R19: High fever, high headache → High risk'
    ))

    # Rule 20: Low oxygen with high fever → High risk
    rules.append(ctrl.Rule(
        oxygen['low'] & fever['high'],
        risk['high'],
        label='R20: Low oxygen, high fever → High risk'
    ))

    # Rule 21: Old age with high fatigue and high fever → High risk
    rules.append(ctrl.Rule(
        age['old'] & fatigue['high'] & fever['high'],
        risk['high'],
        label='R21: Old, high fatigue, high fever → High risk'
    ))

    # Rule 22: High heart rate with high fever → High risk
    rules.append(ctrl.Rule(
        heart_rate['high'] & fever['high'],
        risk['high'],
        label='R22: High heart rate, high fever → High risk'
    ))

    # Rule 23: Severe cough with high fatigue and high headache → High risk
    rules.append(ctrl.Rule(
        cough['severe'] & fatigue['high'] & headache['high'],
        risk['high'],
        label='R23: Severe cough, high fatigue, high headache → High risk'
    ))

    # Rule 24: Low oxygen with severe cough → High risk
    rules.append(ctrl.Rule(
        oxygen['low'] & cough['severe'],
        risk['high'],
        label='R24: Low oxygen, severe cough → High risk'
    ))

    # Rule 25: All primary symptoms high → High risk
    rules.append(ctrl.Rule(
        fever['high'] & cough['severe'] & headache['high'] & fatigue['high'],
        risk['high'],
        label='R25: All symptoms high → High risk'
    ))

    return rules


def get_rule_descriptions():
    """Return human-readable descriptions of all rules for explainability."""
    return {
        'R1': 'All primary symptoms (fever, cough, headache, fatigue) are at low/none levels',
        'R2': 'Low fever with no cough detected',
        'R3': 'Low fever combined with low headache intensity',
        'R4': 'Young patient with low fatigue and low fever',
        'R5': 'Good oxygen saturation with low fever and no cough',
        'R6': 'Normal heart rate with low fever and low fatigue',
        'R7': 'Only mild cough present, all other symptoms are low',
        'R8': 'Moderate fever accompanied by mild cough',
        'R9': 'High fatigue with medium-level headache',
        'R10': 'Moderate fever with medium headache intensity',
        'R11': 'Medium fatigue level with mild cough',
        'R12': 'Middle-aged patient with moderate fever and medium fatigue',
        'R13': 'Normal oxygen levels but moderate fever with mild cough',
        'R14': 'Both headache and fatigue at medium levels',
        'R15': 'Mild cough with moderate fever but low fatigue',
        'R16': 'Low fever but high headache intensity',
        'R17': 'High fever combined with severe cough — major respiratory concern',
        'R18': 'High fever with high fatigue — systemic infection indicators',
        'R19': 'High fever with severe headache — potential meningeal involvement',
        'R20': 'Low oxygen saturation with high fever — critical respiratory concern',
        'R21': 'Elderly patient with high fatigue and high fever — vulnerable population',
        'R22': 'Elevated heart rate with high fever — cardiovascular stress',
        'R23': 'Severe cough with high fatigue and headache — multi-symptom severity',
        'R24': 'Low oxygen with severe cough — potential pneumonia/COVID',
        'R25': 'All primary symptoms at maximum severity — critical condition',
    }
