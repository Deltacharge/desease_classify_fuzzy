# 🧬 Fuzzy Logic-Based Disease Diagnosis System

An intelligent healthcare decision-support system that predicts disease risk severity (**Low**, **Medium**, **High**) using **fuzzy logic** based on patient symptoms. Built with FastAPI, scikit-fuzzy, and a modern vanilla HTML/CSS/JS frontend.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green?logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Features

- **Fuzzy Logic Engine** — 25 expert rules using Mamdani inference with centroid defuzzification
- **8 Input Variables** — Fever, cough, headache, fatigue, age, oxygen, heart rate
- **Disease Mapping** — Risk score → disease prediction with detailed explanations
- **Interactive Web UI** — Premium dark-mode dashboard with glassmorphism design
- **REST API** — Full API with auto-generated OpenAPI documentation
- **User Authentication** — JWT-based login/registration system
- **History Tracking** — View, manage, and export past predictions
- **Visualizations** — Membership function plots, rule activation charts, risk gauges
- **Export Reports** — PDF and CSV export of prediction history
- **CLI Interface** — Command-line tool for quick testing
- **Explainability** — Shows which rules fired and why
- **Mobile Responsive** — Works on all device sizes

---

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Frontend    │────▶│  FastAPI      │────▶│  Fuzzy Engine    │
│  HTML/CSS/JS │◀────│  REST API     │◀────│  scikit-fuzzy    │
└─────────────┘     └──────┬───────┘     └─────────────────┘
                           │
                    ┌──────▼───────┐
                    │   SQLite DB   │
                    │  (diagnosis.db)│
                    └──────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Setup

```bash
# Clone/navigate to the project
cd Soft_Computing

# Option 1: Quick start script
chmod +x run.sh
./run.sh

# Option 2: Manual setup
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### Access

| Interface | URL |
|---|---|
| **Web UI** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/api/health |

---

## 🖥️ CLI Usage

```bash
# Interactive mode
python cli.py

# Direct input mode
python cli.py --fever 102 --cough 7 --headache 6 --fatigue 8

# With optional parameters
python cli.py --fever 103 --cough 8 --headache 7 --fatigue 9 --age 65 --oxygen 90
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/predict/` | Run disease risk prediction |
| GET | `/api/symptoms/` | Get symptom metadata |
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login and get JWT token |
| GET | `/api/history/` | Get prediction history |
| GET | `/api/history/stats` | Get user statistics |
| DELETE | `/api/history/{id}` | Delete a prediction |
| GET | `/api/history/export/csv` | Export history as CSV |
| GET | `/api/history/export/pdf` | Export history as PDF |
| GET | `/api/visualize/membership/{var}` | Get membership plot |
| GET | `/api/visualize/gauge/{score}` | Get risk gauge image |
| GET | `/api/health` | System health check |

### Example Prediction Request

```bash
curl -X POST http://localhost:8000/api/predict/ \
  -H "Content-Type: application/json" \
  -d '{
    "fever": 102.5,
    "cough": 7,
    "headache": 6,
    "fatigue": 8,
    "age": 55,
    "oxygen": 93,
    "heart_rate": 95
  }'
```

---

## 🧠 Fuzzy Logic Details

### Input Variables & Membership Functions

| Variable | Range | Fuzzy Sets | MF Type |
|---|---|---|---|
| Fever | 95–104 °F | Low, Moderate, High | Trapezoidal + Triangular |
| Cough | 0–10 | None, Mild, Severe | Triangular + Trapezoidal |
| Headache | 0–10 | Low, Medium, High | Trapezoidal + Triangular |
| Fatigue | 0–10 | Low, Medium, High | Trapezoidal + Triangular |
| Age | 0–100 | Young, Middle, Old | Trapezoidal |
| Oxygen | 80–100% | Low, Normal, High | Trapezoidal + Triangular |
| Heart Rate | 40–200 bpm | Low, Normal, High | Trapezoidal |
| **Risk** (output) | 0–100 | Low, Medium, High | Trapezoidal + Triangular |

### Sample Rules (25 total)

| # | Rule | Output |
|---|---|---|
| R1 | IF Fever=Low AND Cough=None AND Headache=Low AND Fatigue=Low | Risk=Low |
| R17 | IF Fever=High AND Cough=Severe | Risk=High |
| R20 | IF Oxygen=Low AND Fever=High | Risk=High |
| R25 | IF Fever=High AND Cough=Severe AND Headache=High AND Fatigue=High | Risk=High |

---

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test suite
python -m pytest tests/test_fuzzy_engine.py -v
python -m pytest tests/test_api.py -v
python -m pytest tests/test_disease_mapper.py -v
```

---

## 📁 Project Structure

```
Soft_Computing/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # Configuration
│   ├── database.py                # SQLite database
│   ├── auth/                      # Authentication module
│   │   ├── models.py              # Pydantic schemas
│   │   ├── routes.py              # Auth endpoints
│   │   └── utils.py               # JWT & password utilities
│   ├── fuzzy_engine/              # Fuzzy logic core
│   │   ├── variables.py           # Membership functions
│   │   ├── rules.py               # 25 expert rules
│   │   ├── engine.py              # Inference engine
│   │   └── disease_mapper.py      # Risk → disease mapping
│   ├── routes/                    # API routes
│   │   ├── predict.py             # /predict endpoint
│   │   ├── symptoms.py            # /symptoms endpoint
│   │   └── history.py             # /history endpoints
│   ├── visualization/             # Plot generation
│   │   └── plots.py               # Matplotlib visualizations
│   ├── export/                    # Report generation
│   │   └── report.py              # PDF export
│   └── requirements.txt           # Python dependencies
├── frontend/
│   ├── index.html                 # Login/Register page
│   ├── dashboard.html             # Main diagnosis UI
│   ├── history.html               # History dashboard
│   ├── css/style.css              # Design system
│   └── js/
│       ├── utils.js               # Shared utilities
│       ├── auth.js                # Auth logic
│       ├── app.js                 # Main app logic
│       └── charts.js              # Chart.js visualizations
├── tests/
│   ├── test_fuzzy_engine.py       # Engine unit tests
│   ├── test_api.py                # API endpoint tests
│   └── test_disease_mapper.py     # Mapping tests
├── docs/                          # Documentation
├── cli.py                         # CLI interface
├── run.sh                         # Quick start script
└── README.md                      # This file
```

---

## 👥 Team Division

| Member | Role | Responsibilities |
|---|---|---|
| **Member 1** | Fuzzy Logic Engineer | `backend/fuzzy_engine/` — variables, rules, engine |
| **Member 2** | Backend Developer | `backend/main.py`, routes, auth, database |
| **Member 3** | Frontend Developer | `frontend/` — HTML, CSS, JS, visualizations |
| **Member 4** | Data & Testing | `tests/`, `docs/`, CLI, validation |

---

## 🛠️ Tech Stack

- **Python 3.8+** — Core language
- **scikit-fuzzy** — Fuzzy logic inference
- **FastAPI** — REST API framework
- **SQLite** — Database storage
- **HTML/CSS/JS** — Frontend (vanilla, no frameworks)
- **Chart.js** — Interactive client-side charts
- **Matplotlib** — Server-side plot generation
- **ReportLab** — PDF report generation
- **JWT (python-jose)** — Authentication
- **Rich** — CLI formatting

---

## ⚕️ Disclaimer

This system is an **AI-based decision support tool** designed for educational purposes. It is **NOT a substitute** for professional medical diagnosis. Always consult a qualified healthcare provider for medical decisions.

---

## 📄 License

This project is developed for academic/educational purposes.
