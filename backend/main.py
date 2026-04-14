"""
Fuzzy Logic-Based Disease Diagnosis System
==========================================
Main FastAPI application entry point.

Provides REST API for disease risk prediction using fuzzy logic,
user authentication, prediction history, and visualizations.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from .config import CORS_ORIGINS, FRONTEND_DIR
from .database import init_database
from .auth.routes import router as auth_router
from .auth.utils import require_auth, get_current_user
from .routes.predict import router as predict_router
from .routes.symptoms import router as symptoms_router
from .routes.history import router as history_router
from .visualization.plots import (
    generate_membership_plot, generate_all_membership_plots,
    generate_rule_activation_chart, generate_risk_gauge
)
from .export.report import generate_pdf_report


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    # Initialize database on startup
    init_database()
    print("✅ Database initialized")
    print("🧠 Fuzzy engine ready")
    print(f"🌐 Frontend serving from: {FRONTEND_DIR}")
    yield
    print("👋 Shutting down...")


app = FastAPI(
    title="Fuzzy Disease Diagnosis System",
    description=(
        "An intelligent healthcare decision-support system that predicts "
        "disease risk severity using fuzzy logic based on patient symptoms."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth_router)
app.include_router(predict_router)
app.include_router(symptoms_router)
app.include_router(history_router)


# ─── Visualization Endpoints ──────────────────────────────────────────────

@app.get("/api/visualize/membership/{variable_name}", tags=["Visualization"])
async def get_membership_plot(variable_name: str):
    """Get the membership function plot for a specific variable."""
    try:
        image_data = generate_membership_plot(variable_name)
        return {"image": image_data, "variable": variable_name}
    except ValueError as e:
        return JSONResponse(status_code=400, content={"detail": str(e)})


@app.get("/api/visualize/membership", tags=["Visualization"])
async def get_all_membership_plots():
    """Get membership function plots for all variables."""
    plots = generate_all_membership_plots()
    return {"plots": plots}


@app.post("/api/visualize/rules", tags=["Visualization"])
async def get_rule_activation_plot(rules_fired: list):
    """Generate a rule activation strength chart."""
    image_data = generate_rule_activation_chart(rules_fired)
    return {"image": image_data}


@app.get("/api/visualize/gauge/{risk_score}", tags=["Visualization"])
async def get_risk_gauge(risk_score: float):
    """Generate a risk gauge visualization."""
    risk_score = max(0, min(100, risk_score))
    image_data = generate_risk_gauge(risk_score)
    return {"image": image_data}


# ─── PDF Export Endpoint ──────────────────────────────────────────────────

@app.get("/api/history/export/pdf", tags=["Export"])
async def export_pdf(current_user: dict = Depends(require_auth)):
    """Export prediction history as a PDF report."""
    from .database import get_connection, dict_from_row

    conn = get_connection()
    try:
        rows = conn.execute(
            '''SELECT * FROM predictions
               WHERE user_id = ?
               ORDER BY created_at DESC''',
            (current_user['id'],)
        ).fetchall()

        predictions = [dict_from_row(r) for r in rows]
        pdf_bytes = generate_pdf_report(predictions, current_user)

        from fastapi.responses import Response
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=diagnosis_report.pdf"
            }
        )
    finally:
        conn.close()


# ─── Frontend Static Files ───────────────────────────────────────────────

# Serve frontend static files
if os.path.exists(FRONTEND_DIR):
    app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
    app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")
    if os.path.exists(os.path.join(FRONTEND_DIR, "assets")):
        app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIR, "assets")), name="assets")


@app.get("/", tags=["Frontend"])
async def serve_index():
    """Serve the login/register page."""
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/dashboard", tags=["Frontend"])
async def serve_dashboard():
    """Serve the main dashboard page."""
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))


@app.get("/history", tags=["Frontend"])
async def serve_history():
    """Serve the history page."""
    return FileResponse(os.path.join(FRONTEND_DIR, "history.html"))


# ─── Health Check ─────────────────────────────────────────────────────────

@app.get("/api/health", tags=["System"])
async def health_check():
    """System health check endpoint."""
    return {
        "status": "healthy",
        "service": "Fuzzy Disease Diagnosis System",
        "version": "1.0.0",
    }
