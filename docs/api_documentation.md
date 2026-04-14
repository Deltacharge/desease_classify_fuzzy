# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

The API uses JWT Bearer token authentication. Include the token in the `Authorization` header:

```
Authorization: Bearer <your_token>
```

---

## Endpoints

### Authentication

#### POST `/api/auth/register`

Register a new user account.

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword",
  "full_name": "John Doe"
}
```

**Response (201):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe"
}
```

---

#### POST `/api/auth/login`

Authenticate and receive a JWT token.

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "securepassword"
}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1...",
  "token_type": "bearer",
  "username": "john_doe",
  "user_id": 1
}
```

---

### Prediction

#### POST `/api/predict/`

Run disease risk prediction using fuzzy logic.

**Request Body:**
```json
{
  "fever": 102.5,
  "cough": 7,
  "headache": 6,
  "fatigue": 8,
  "age": 55,
  "oxygen": 93,
  "heart_rate": 95
}
```

| Field | Type | Required | Range | Description |
|---|---|---|---|---|
| fever | float | ✅ | 95–104 | Temperature in °F |
| cough | float | ✅ | 0–10 | Cough severity |
| headache | float | ✅ | 0–10 | Headache intensity |
| fatigue | float | ✅ | 0–10 | Fatigue level |
| age | float | ❌ | 0–100 | Patient age |
| oxygen | float | ❌ | 80–100 | SpO2 percentage |
| heart_rate | float | ❌ | 40–200 | Heart rate (bpm) |

**Response (200):**
```json
{
  "prediction_id": 42,
  "risk_score": 72.5,
  "risk_level": "High",
  "diseases": [
    {
      "name": "COVID-19 / Severe Respiratory Infection",
      "probability": "Most Likely",
      "description": "A severe respiratory infection..."
    }
  ],
  "severity_label": "High Risk",
  "color": "#ef4444",
  "advice": "⚠️ Your symptoms suggest a serious condition...",
  "urgency": "Immediate",
  "explanation": "The system computed a risk score of 72.5...",
  "rules_fired": [
    {
      "rule_id": "R17",
      "strength": 0.85,
      "description": "High fever combined with severe cough"
    }
  ],
  "contributing_factors": [
    {
      "symptom": "Fever",
      "variable": "fever",
      "contribution": 0.9,
      "input_value": 102.5
    }
  ],
  "membership_values": {
    "fever": {"low": 0, "moderate": 0.3, "high": 0.8}
  },
  "input_values": {
    "fever": 102.5,
    "cough": 7
  }
}
```

---

### Symptoms

#### GET `/api/symptoms/`

Get metadata about available symptom inputs.

**Response (200):**
```json
{
  "required": [
    {
      "id": "fever",
      "name": "Fever",
      "unit": "°F",
      "min": 95,
      "max": 104,
      "step": 0.1,
      "default": 98.6,
      "description": "Body temperature in Fahrenheit",
      "icon": "🌡️"
    }
  ],
  "optional": [...]
}
```

---

### History

#### GET `/api/history/`

Get paginated prediction history. **Requires authentication.**

**Query Parameters:**
| Parameter | Type | Default | Description |
|---|---|---|---|
| page | int | 1 | Page number |
| per_page | int | 20 | Items per page (max 100) |

**Response (200):**
```json
{
  "predictions": [...],
  "total": 42,
  "page": 1,
  "per_page": 20,
  "total_pages": 3
}
```

---

#### GET `/api/history/stats`

Get summary statistics. **Requires authentication.**

**Response (200):**
```json
{
  "total_predictions": 42,
  "risk_distribution": {"Low": 20, "Medium": 15, "High": 7},
  "average_risk_score": 45.2,
  "most_common_disease": "Influenza (Flu)",
  "recent_alerts": [...]
}
```

---

#### GET `/api/history/export/csv`

Export history as CSV file. **Requires authentication.**

#### GET `/api/history/export/pdf`

Export history as PDF report. **Requires authentication.**

---

### Visualization

#### GET `/api/visualize/membership/{variable_name}`

Get membership function plot as base64 PNG.

**Valid variable names:** `fever`, `cough`, `headache`, `fatigue`, `age`, `oxygen`, `heart_rate`, `risk`

**Response (200):**
```json
{
  "image": "iVBORw0KGgo...",
  "variable": "fever"
}
```

#### GET `/api/visualize/gauge/{risk_score}`

Get risk gauge visualization.

---

### System

#### GET `/api/health`

Health check endpoint.

**Response (200):**
```json
{
  "status": "healthy",
  "service": "Fuzzy Disease Diagnosis System",
  "version": "1.0.0"
}
```

---

## Error Responses

| Status | Description |
|---|---|
| 400 | Bad request (invalid parameters) |
| 401 | Unauthorized (missing/invalid token) |
| 404 | Resource not found |
| 409 | Conflict (duplicate username/email) |
| 422 | Validation error (missing/invalid fields) |
| 500 | Internal server error |

```json
{
  "detail": "Error description message"
}
```
