"""
Prediction Route
================
Main endpoint for disease risk prediction using fuzzy logic.
"""

import json
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional

from ..fuzzy_engine.engine import get_engine
from ..fuzzy_engine.disease_mapper import map_risk_to_disease
from ..database import get_connection
from ..auth.utils import get_current_user

router = APIRouter(prefix="/api/predict", tags=["Prediction"])


class PredictionRequest(BaseModel):
    fever: float = Field(..., ge=95, le=104, description="Body temperature in °F")
    cough: float = Field(..., ge=0, le=10, description="Cough severity 0-10")
    headache: float = Field(..., ge=0, le=10, description="Headache intensity 0-10")
    fatigue: float = Field(..., ge=0, le=10, description="Fatigue level 0-10")
    age: Optional[float] = Field(None, ge=0, le=100, description="Patient age")
    oxygen: Optional[float] = Field(None, ge=80, le=100, description="Oxygen saturation %")
    heart_rate: Optional[float] = Field(None, ge=40, le=200, description="Heart rate bpm")


@router.post("/")
async def predict(
    request: PredictionRequest,
    current_user: Optional[dict] = Depends(get_current_user)
):
    """
    Predict disease risk based on patient symptoms using fuzzy logic.

    Returns risk score, risk level, possible diseases, explanation,
    fired rules, and contributing factors.
    """
    try:
        engine = get_engine()

        # Build symptoms dict
        symptoms = {
            'fever': request.fever,
            'cough': request.cough,
            'headache': request.headache,
            'fatigue': request.fatigue,
        }

        if request.age is not None:
            symptoms['age'] = request.age
        if request.oxygen is not None:
            symptoms['oxygen'] = request.oxygen
        if request.heart_rate is not None:
            symptoms['heart_rate'] = request.heart_rate

        # Run fuzzy inference
        result = engine.predict(symptoms)

        # Map to diseases
        disease_info = map_risk_to_disease(
            result['risk_score'],
            result['risk_level'],
            result['contributing_factors']
        )

        # Store prediction in database
        prediction_id = _store_prediction(
            user_id=current_user['id'] if current_user else None,
            request=request,
            result=result,
            disease_info=disease_info,
        )

        return {
            'prediction_id': prediction_id,
            'risk_score': result['risk_score'],
            'risk_level': result['risk_level'],
            'diseases': disease_info['diseases'],
            'severity_label': disease_info['severity_label'],
            'color': disease_info['color'],
            'advice': disease_info['advice'],
            'urgency': disease_info['urgency'],
            'explanation': disease_info['explanation'],
            'rules_fired': result['rules_fired'],
            'contributing_factors': result['contributing_factors'],
            'membership_values': result['membership_values'],
            'input_values': result['input_values'],
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


def _store_prediction(user_id, request, result, disease_info):
    """Store a prediction in the database."""
    conn = get_connection()
    try:
        primary_disease = disease_info['diseases'][0]['name'] if disease_info['diseases'] else 'Unknown'

        cursor = conn.execute(
            '''INSERT INTO predictions
            (user_id, fever, cough, headache, fatigue, age, oxygen, heart_rate,
             risk_score, risk_level, disease, explanation, rules_fired)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                user_id,
                request.fever,
                request.cough,
                request.headache,
                request.fatigue,
                request.age,
                request.oxygen,
                request.heart_rate,
                result['risk_score'],
                result['risk_level'],
                primary_disease,
                disease_info['explanation'],
                json.dumps(result['rules_fired']),
            )
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()
