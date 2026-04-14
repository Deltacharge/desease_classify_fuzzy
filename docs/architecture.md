# System Architecture

## High-Level Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend Layer"]
        UI["Web UI<br>(HTML/CSS/JS)"]
        Charts["Chart.js<br>Visualizations"]
    end

    subgraph Backend["Backend Layer (FastAPI)"]
        API["REST API<br>Router"]
        Auth["Auth Module<br>(JWT)"]
        Predict["Prediction<br>Handler"]
        History["History<br>Manager"]
        Viz["Visualization<br>Generator"]
        Export["Export Module<br>(PDF/CSV)"]
    end

    subgraph Core["Fuzzy Logic Core"]
        Engine["Inference Engine<br>(Mamdani)"]
        Vars["Fuzzy Variables<br>(8 inputs + 1 output)"]
        Rules["Rule Base<br>(25 rules)"]
        Mapper["Disease<br>Mapper"]
    end

    subgraph Storage["Data Layer"]
        DB["SQLite DB<br>(diagnosis.db)"]
    end

    UI --> API
    Charts --> API
    API --> Auth
    API --> Predict
    API --> History
    API --> Viz
    API --> Export

    Predict --> Engine
    Engine --> Vars
    Engine --> Rules
    Predict --> Mapper

    History --> DB
    Auth --> DB
    Predict --> DB

    Viz --> Vars
    Export --> DB
```

## Request Flow — Prediction

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant F as Frontend (JS)
    participant A as FastAPI Server
    participant E as Fuzzy Engine
    participant M as Disease Mapper
    participant D as SQLite DB

    U->>F: Adjust symptom sliders
    U->>F: Click "Analyze Symptoms"
    F->>A: POST /api/predict/
    A->>E: predict(symptoms)
    E->>E: Fuzzify inputs
    E->>E: Apply 25 rules (Mamdani)
    E->>E: Aggregate & defuzzify (centroid)
    E-->>A: {risk_score, rules_fired, ...}
    A->>M: map_risk_to_disease(score)
    M-->>A: {diseases, explanation, advice}
    A->>D: INSERT INTO predictions
    A-->>F: Full prediction result
    F->>F: Render results + chart
    F-->>U: Display risk assessment
```

## Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as FastAPI
    participant D as SQLite

    U->>F: Enter credentials
    F->>A: POST /api/auth/login
    A->>D: SELECT user WHERE username = ?
    A->>A: Verify bcrypt hash
    A->>A: Generate JWT token
    A-->>F: {access_token, username}
    F->>F: Store token in localStorage
    F-->>U: Redirect to dashboard
```

## Component Details

### Fuzzy Engine Components

| Component | File | Description |
|---|---|---|
| Variables | `fuzzy_engine/variables.py` | Defines universes and membership functions |
| Rules | `fuzzy_engine/rules.py` | 25 IF-THEN rules with descriptions |
| Engine | `fuzzy_engine/engine.py` | Wraps ControlSystem, handles prediction |
| Mapper | `fuzzy_engine/disease_mapper.py` | Maps scores to diseases |

### API Components

| Component | File | Endpoints |
|---|---|---|
| Auth | `auth/routes.py` | `/api/auth/register`, `/api/auth/login` |
| Predict | `routes/predict.py` | `/api/predict/` |
| Symptoms | `routes/symptoms.py` | `/api/symptoms/` |
| History | `routes/history.py` | `/api/history/`, `/api/history/export/*` |

### Database Schema

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string email UK
        string hashed_password
        string full_name
        timestamp created_at
    }

    PREDICTIONS {
        int id PK
        int user_id FK
        float fever
        float cough
        float headache
        float fatigue
        float age
        float oxygen
        float heart_rate
        float risk_score
        string risk_level
        string disease
        text explanation
        text rules_fired
        timestamp created_at
    }

    USERS ||--o{ PREDICTIONS : has
```
