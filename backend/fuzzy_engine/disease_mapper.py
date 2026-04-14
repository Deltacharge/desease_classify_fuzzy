"""
Disease Mapping Layer
=====================
Maps fuzzy risk scores to possible diseases with detailed explanations.
"""


# Disease mapping database
DISEASE_MAP = {
    'Low': {
        'diseases': [
            {
                'name': 'Common Cold',
                'probability': 'Most Likely',
                'description': 'A mild viral infection of the upper respiratory tract.',
            },
            {
                'name': 'Seasonal Allergies',
                'probability': 'Possible',
                'description': 'Allergic reaction to environmental triggers.',
            },
        ],
        'severity_label': 'Low Risk',
        'color': '#10b981',
        'advice': (
            'Your symptoms suggest a mild condition. Rest, stay hydrated, and monitor your '
            'symptoms. Over-the-counter medications may help. If symptoms persist for more '
            'than 7 days, consult a healthcare provider.'
        ),
        'urgency': 'Routine',
    },
    'Medium': {
        'diseases': [
            {
                'name': 'Influenza (Flu)',
                'probability': 'Most Likely',
                'description': 'A contagious respiratory illness caused by influenza viruses.',
            },
            {
                'name': 'Viral Infection',
                'probability': 'Possible',
                'description': 'A moderate viral infection requiring rest and monitoring.',
            },
            {
                'name': 'Sinusitis',
                'probability': 'Possible',
                'description': 'Inflammation of the sinuses, often following a cold.',
            },
        ],
        'severity_label': 'Medium Risk',
        'color': '#f59e0b',
        'advice': (
            'Your symptoms indicate a moderate condition. Consider scheduling a doctor visit '
            'within the next 24-48 hours. Rest and hydrate. Take prescribed medications if '
            'available. Monitor for worsening symptoms such as difficulty breathing or '
            'persistent high fever.'
        ),
        'urgency': 'Soon',
    },
    'High': {
        'diseases': [
            {
                'name': 'COVID-19 / Severe Respiratory Infection',
                'probability': 'Most Likely',
                'description': (
                    'A severe respiratory infection that may require immediate medical '
                    'attention and testing.'
                ),
            },
            {
                'name': 'Pneumonia',
                'probability': 'Possible',
                'description': 'A serious lung infection causing inflammation of the air sacs.',
            },
            {
                'name': 'Severe Influenza',
                'probability': 'Possible',
                'description': 'A severe case of flu with complications.',
            },
        ],
        'severity_label': 'High Risk',
        'color': '#ef4444',
        'advice': (
            '⚠️ Your symptoms suggest a serious condition. SEEK IMMEDIATE MEDICAL ATTENTION. '
            'Contact your doctor or visit an emergency room as soon as possible. If you '
            'experience difficulty breathing, chest pain, or confusion, call emergency '
            'services immediately. Isolate yourself from others until evaluated.'
        ),
        'urgency': 'Immediate',
    },
}


def map_risk_to_disease(risk_score: float, risk_level: str, contributing_factors: list) -> dict:
    """
    Map a fuzzy risk score and level to possible diseases with explanations.

    Args:
        risk_score: Numeric risk score (0-100)
        risk_level: 'Low', 'Medium', or 'High'
        contributing_factors: List of contributing factor dicts

    Returns:
        dict with disease predictions, advice, and explanation
    """
    mapping = DISEASE_MAP.get(risk_level, DISEASE_MAP['Medium'])

    # Generate detailed explanation based on contributing factors
    explanation = _generate_explanation(risk_score, risk_level, contributing_factors)

    return {
        'diseases': mapping['diseases'],
        'severity_label': mapping['severity_label'],
        'color': mapping['color'],
        'advice': mapping['advice'],
        'urgency': mapping['urgency'],
        'explanation': explanation,
    }


def _generate_explanation(risk_score: float, risk_level: str,
                          contributing_factors: list) -> str:
    """Generate a human-readable explanation of the prediction."""
    lines = []

    lines.append(
        f"The system computed a risk score of {risk_score:.1f}/100, "
        f"classified as {risk_level} Risk."
    )

    # Identify top contributing factors
    significant = [f for f in contributing_factors if f['contribution'] > 0.1]

    if significant:
        lines.append("\nKey contributing factors (ranked by impact):")
        for i, factor in enumerate(significant[:5], 1):
            pct = factor['contribution'] * 100
            lines.append(
                f"  {i}. {factor['symptom']}: {pct:.0f}% contribution "
                f"(input value: {factor['input_value']})"
            )

    # Add context based on risk level
    if risk_level == 'Low':
        lines.append(
            "\nThe combination of mild symptoms suggests a minor condition "
            "that typically resolves on its own with basic self-care."
        )
    elif risk_level == 'Medium':
        lines.append(
            "\nThe presence of moderate symptoms across multiple indicators "
            "suggests a condition that may benefit from professional medical "
            "evaluation to prevent complications."
        )
    else:
        lines.append(
            "\nMultiple severe symptoms are present simultaneously, indicating "
            "a potentially serious condition that requires prompt medical "
            "intervention. This assessment is based on fuzzy logic analysis "
            "and should be confirmed by a healthcare professional."
        )

    lines.append(
        "\n⚕️ DISCLAIMER: This is an AI-based decision support tool and is NOT "
        "a substitute for professional medical diagnosis. Always consult a "
        "qualified healthcare provider for medical decisions."
    )

    return '\n'.join(lines)
