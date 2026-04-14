"""
API Endpoint Tests
==================
Tests for FastAPI endpoints using TestClient.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from backend.main import app
from backend.database import init_database


@pytest.fixture(autouse=True)
def setup_db():
    """Ensure database is initialized before tests."""
    init_database()
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_token(client):
    """Register a test user and return their auth token."""
    # Register
    client.post("/api/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
    })

    # Login
    response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "testpassword123",
    })

    if response.status_code == 200:
        return response.json()["access_token"]

    # User might already exist, just login
    response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "testpassword123",
    })
    return response.json()["access_token"]


class TestHealthCheck:
    def test_health_endpoint(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestAuth:
    def test_register(self, client):
        response = client.post("/api/auth/register", json={
            "username": "newuser123",
            "email": "new123@example.com",
            "password": "password123",
        })
        assert response.status_code in [201, 409]  # 409 if already exists

    def test_login_success(self, client, auth_token):
        assert auth_token is not None
        assert len(auth_token) > 0

    def test_login_failure(self, client):
        response = client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "wrongpass",
        })
        assert response.status_code == 401

    def test_duplicate_registration(self, client):
        data = {
            "username": "dupuser",
            "email": "dup@example.com",
            "password": "password123",
        }
        client.post("/api/auth/register", json=data)
        response = client.post("/api/auth/register", json=data)
        assert response.status_code == 409


class TestSymptoms:
    def test_get_symptoms_metadata(self, client):
        response = client.get("/api/symptoms/")
        assert response.status_code == 200
        data = response.json()
        assert "required" in data
        assert "optional" in data
        assert len(data["required"]) == 4
        assert len(data["optional"]) == 3


class TestPrediction:
    def test_predict_low_risk(self, client):
        response = client.post("/api/predict/", json={
            "fever": 97.0,
            "cough": 0,
            "headache": 0,
            "fatigue": 0,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["risk_level"] == "Low"
        assert "prediction_id" in data
        assert "diseases" in data
        assert "rules_fired" in data

    def test_predict_high_risk(self, client):
        response = client.post("/api/predict/", json={
            "fever": 103.5,
            "cough": 9,
            "headache": 9,
            "fatigue": 9,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["risk_level"] == "High"

    def test_predict_with_optional(self, client):
        response = client.post("/api/predict/", json={
            "fever": 101,
            "cough": 5,
            "headache": 5,
            "fatigue": 5,
            "age": 65,
            "oxygen": 92,
            "heart_rate": 95,
        })
        assert response.status_code == 200

    def test_predict_invalid_fever(self, client):
        response = client.post("/api/predict/", json={
            "fever": 200,  # Out of range
            "cough": 5,
            "headache": 5,
            "fatigue": 5,
        })
        assert response.status_code == 422  # Validation error

    def test_predict_missing_field(self, client):
        response = client.post("/api/predict/", json={
            "fever": 100,
            # Missing cough, headache, fatigue
        })
        assert response.status_code == 422


class TestVisualization:
    def test_membership_plot(self, client):
        response = client.get("/api/visualize/membership/fever")
        assert response.status_code == 200
        data = response.json()
        assert "image" in data
        assert len(data["image"]) > 100  # Base64 string should be long

    def test_invalid_variable_plot(self, client):
        response = client.get("/api/visualize/membership/nonexistent")
        assert response.status_code == 400

    def test_risk_gauge(self, client):
        response = client.get("/api/visualize/gauge/75.5")
        assert response.status_code == 200
        data = response.json()
        assert "image" in data


class TestHistory:
    def test_history_requires_auth(self, client):
        response = client.get("/api/history/")
        assert response.status_code == 401

    def test_history_with_auth(self, client, auth_token):
        response = client.get(
            "/api/history/",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "predictions" in data
        assert "total" in data

    def test_stats_with_auth(self, client, auth_token):
        response = client.get(
            "/api/history/stats",
            headers={"Authorization": f"Bearer {auth_token}"}
        )
        assert response.status_code == 200
