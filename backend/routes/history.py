"""
History Routes
==============
CRUD endpoints for prediction history with export capabilities.
"""

import json
import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from typing import Optional

from ..database import get_connection, dict_from_row
from ..auth.utils import require_auth

router = APIRouter(prefix="/api/history", tags=["History"])


@router.get("/")
async def get_history(
    current_user: dict = Depends(require_auth),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    """Get paginated prediction history for the authenticated user."""
    conn = get_connection()
    try:
        offset = (page - 1) * per_page

        # Get total count
        total = conn.execute(
            "SELECT COUNT(*) FROM predictions WHERE user_id = ?",
            (current_user['id'],)
        ).fetchone()[0]

        # Get paginated results
        rows = conn.execute(
            '''SELECT id, fever, cough, headache, fatigue, age, oxygen, heart_rate,
                      risk_score, risk_level, disease, created_at
               FROM predictions
               WHERE user_id = ?
               ORDER BY created_at DESC
               LIMIT ? OFFSET ?''',
            (current_user['id'], per_page, offset)
        ).fetchall()

        return {
            'predictions': [dict_from_row(r) for r in rows],
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page,
        }
    finally:
        conn.close()


@router.get("/stats")
async def get_stats(current_user: dict = Depends(require_auth)):
    """Get summary statistics for the authenticated user."""
    conn = get_connection()
    try:
        stats = {}

        # Total predictions
        stats['total_predictions'] = conn.execute(
            "SELECT COUNT(*) FROM predictions WHERE user_id = ?",
            (current_user['id'],)
        ).fetchone()[0]

        # Risk level distribution
        rows = conn.execute(
            '''SELECT risk_level, COUNT(*) as count
               FROM predictions WHERE user_id = ?
               GROUP BY risk_level''',
            (current_user['id'],)
        ).fetchall()
        stats['risk_distribution'] = {r['risk_level']: r['count'] for r in rows}

        # Average risk score
        avg = conn.execute(
            "SELECT AVG(risk_score) FROM predictions WHERE user_id = ?",
            (current_user['id'],)
        ).fetchone()[0]
        stats['average_risk_score'] = round(avg, 2) if avg else 0

        # Most common disease
        most_common = conn.execute(
            '''SELECT disease, COUNT(*) as count
               FROM predictions WHERE user_id = ?
               GROUP BY disease ORDER BY count DESC LIMIT 1''',
            (current_user['id'],)
        ).fetchone()
        stats['most_common_disease'] = most_common['disease'] if most_common else None

        # Recent high-risk alerts
        high_risk = conn.execute(
            '''SELECT id, risk_score, disease, created_at
               FROM predictions
               WHERE user_id = ? AND risk_level = 'High'
               ORDER BY created_at DESC LIMIT 5''',
            (current_user['id'],)
        ).fetchall()
        stats['recent_alerts'] = [dict_from_row(r) for r in high_risk]

        return stats
    finally:
        conn.close()


@router.get("/{prediction_id}")
async def get_prediction(
    prediction_id: int,
    current_user: dict = Depends(require_auth),
):
    """Get a single prediction by ID."""
    conn = get_connection()
    try:
        row = conn.execute(
            '''SELECT * FROM predictions
               WHERE id = ? AND user_id = ?''',
            (prediction_id, current_user['id'])
        ).fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Prediction not found")

        result = dict_from_row(row)
        if result.get('rules_fired'):
            try:
                result['rules_fired'] = json.loads(result['rules_fired'])
            except (json.JSONDecodeError, TypeError):
                pass

        return result
    finally:
        conn.close()


@router.delete("/{prediction_id}")
async def delete_prediction(
    prediction_id: int,
    current_user: dict = Depends(require_auth),
):
    """Delete a prediction by ID."""
    conn = get_connection()
    try:
        result = conn.execute(
            "DELETE FROM predictions WHERE id = ? AND user_id = ?",
            (prediction_id, current_user['id'])
        )
        conn.commit()

        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Prediction not found")

        return {"message": "Prediction deleted successfully"}
    finally:
        conn.close()


@router.get("/export/csv")
async def export_csv(current_user: dict = Depends(require_auth)):
    """Export all predictions as CSV."""
    conn = get_connection()
    try:
        rows = conn.execute(
            '''SELECT id, fever, cough, headache, fatigue, age, oxygen, heart_rate,
                      risk_score, risk_level, disease, created_at
               FROM predictions WHERE user_id = ?
               ORDER BY created_at DESC''',
            (current_user['id'],)
        ).fetchall()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'ID', 'Fever (°F)', 'Cough', 'Headache', 'Fatigue',
            'Age', 'Oxygen (%)', 'Heart Rate (bpm)',
            'Risk Score', 'Risk Level', 'Disease', 'Date'
        ])

        for row in rows:
            writer.writerow([
                row['id'], row['fever'], row['cough'], row['headache'],
                row['fatigue'], row['age'], row['oxygen'], row['heart_rate'],
                row['risk_score'], row['risk_level'], row['disease'],
                row['created_at'],
            ])

        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=diagnosis_history.csv"}
        )
    finally:
        conn.close()
