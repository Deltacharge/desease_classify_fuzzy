"""
Symptoms Metadata Route
=======================
Provides metadata about available symptoms for the frontend.
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/symptoms", tags=["Symptoms"])


SYMPTOMS_METADATA = {
    'required': [
        {
            'id': 'fever',
            'name': 'Fever',
            'unit': '°F',
            'min': 95,
            'max': 104,
            'step': 0.1,
            'default': 98.6,
            'description': 'Body temperature in Fahrenheit',
            'icon': '🌡️',
        },
        {
            'id': 'cough',
            'name': 'Cough Severity',
            'unit': '/10',
            'min': 0,
            'max': 10,
            'step': 0.5,
            'default': 0,
            'description': '0 = No cough, 10 = Severe persistent cough',
            'icon': '😷',
        },
        {
            'id': 'headache',
            'name': 'Headache Intensity',
            'unit': '/10',
            'min': 0,
            'max': 10,
            'step': 0.5,
            'default': 0,
            'description': '0 = No headache, 10 = Excruciating',
            'icon': '🤕',
        },
        {
            'id': 'fatigue',
            'name': 'Fatigue Level',
            'unit': '/10',
            'min': 0,
            'max': 10,
            'step': 0.5,
            'default': 0,
            'description': '0 = Fully energized, 10 = Completely exhausted',
            'icon': '😴',
        },
    ],
    'optional': [
        {
            'id': 'age',
            'name': 'Age',
            'unit': 'years',
            'min': 0,
            'max': 100,
            'step': 1,
            'default': 35,
            'description': 'Patient age in years',
            'icon': '👤',
        },
        {
            'id': 'oxygen',
            'name': 'Oxygen Saturation',
            'unit': '%',
            'min': 80,
            'max': 100,
            'step': 0.5,
            'default': 97,
            'description': 'Blood oxygen saturation level (SpO2)',
            'icon': '💨',
        },
        {
            'id': 'heart_rate',
            'name': 'Heart Rate',
            'unit': 'bpm',
            'min': 40,
            'max': 200,
            'step': 1,
            'default': 75,
            'description': 'Resting heart rate in beats per minute',
            'icon': '❤️',
        },
    ],
}


@router.get("/")
async def get_symptoms():
    """Return metadata about all available symptom inputs."""
    return SYMPTOMS_METADATA
