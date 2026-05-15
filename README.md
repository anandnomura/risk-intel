# Release Risk Intelligence Platform

> AI-Driven Release Risk Intelligence — Predict, Explain, Learn, Govern

[![Backend: FastAPI](https://img.shields.io/badge/backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Frontend: React](https://img.shields.io/badge/frontend-React%20%2B%20Vite-61DAFB?logo=react)](https://vitejs.dev/)
[![ML: XGBoost](https://img.shields.io/badge/ML-XGBoost%20%2B%20SHAP-FF6600)](https://xgboost.readthedocs.io/)
[![DB: SQLite](https://img.shields.io/badge/database-SQLite-003B57?logo=sqlite)](https://www.sqlite.org/)

---

## Executive Summary

The **Release Risk Intelligence Platform** is a self-contained enterprise simulation that demonstrates:

| Capability | Description |
|---|---|
| **Predictive Risk Scoring** | XGBoost ML model scores every release before deployment |
| **SHAP Explainability** | Every prediction backed by human-readable feature importance |
| **CAB Intelligence** | Dynamic governance questions generated per change ticket |
| **Incident Simulation** | Realistic incident engine correlates outcomes to predictions |
| **RCA Correlation** | Prediction vs actual root cause continuously compared |
| **Continuous Learning** | Model retrains automatically as more data accumulates |
| **Executive Dashboards** | 5 operational views for leadership and engineering teams |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     React + Vite Frontend                        │
│  Executive Dashboard | CAB Console | Heatmap | ML | Correlation  │
└────────────────────────────┬────────────────────────────────────┘
                             │ REST API (/api/*)
┌────────────────────────────▼────────────────────────────────────┐
│                     FastAPI Backend                              │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌───────────────┐  │
│  │Simulation│  │ML Engine │  │   SHAP    │  │  CAB Engine   │  │
│  │ Engine   │  │XGBoost   │  │Explainer  │  │  Question Gen │  │
│  └──────────┘  └──────────┘  └───────────┘  └───────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │           APScheduler (simulation + retraining)          │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │ SQLAlchemy ORM
┌────────────────────────────▼────────────────────────────────────┐
│                SQLite Database                                   │
│  applications | change_tickets_info | incident_info             │
│  prediction_outcomes | model_training_history                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## One-Command Startup (Docker)

```bash
git clone <repo>
cd release-risk-intelligence-platform
docker-compose up
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/api/docs |

**At startup, the platform automatically:**
1. Initialises the SQLite database
2. Seeds 25 enterprise applications
3. Generates 10,000 historical change tickets
4. Generates ~2,000 realistic incidents
5. Trains the initial XGBoost model
6. Starts the live simulation engine (new change every 45s)
7. Schedules periodic model retraining (every 60 min)

---

## Local Development (Without Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

---

## Dashboard Pages

| Page | Purpose |
|---|---|
| **Executive Overview** | KPI cards, risk trend, incident trend, top risky apps |
| **CAB Intelligence Console** | Change queue with AI risk analysis + CAB questions |
| **Incident Correlation** | Prediction vs actual RCA outcomes and accuracy trends |
| **ML Explainability** | Model performance, SHAP feature rankings, training history |
| **Enterprise Risk Heatmap** | All 25 apps by risk posture, maturity, incident density |

---

## ML Model

- **Algorithm**: XGBoostClassifier (multiclass)
- **Target**: RCA category (9 classes including NO_INCIDENT)
- **Features**: 18 engineered features from change tickets + app profiles
- **Explainability**: SHAP TreeExplainer with human-readable translations
- **Retraining**: Automatic (hourly) with full dataset

### RCA Categories

```
NO_INCIDENT | CONFIGURATION_ERROR | TESTING_GAP | INFRA_FAILURE
VENDOR_DEPENDENCY | MONITORING_GAP | DB_SCHEMA_ISSUE
ROLLBACK_FAILURE | CAPACITY_ISSUE
```

---

## API Reference

See full Swagger docs at `/api/docs`

| Endpoint | Method | Description |
|---|---|---|
| `/api/apps` | GET | List all enterprise applications |
| `/api/changes` | GET | List change tickets (filterable) |
| `/api/changes/generate` | POST | Generate a new change with ML prediction |
| `/api/incidents` | GET | List all incidents |
| `/api/predictions/{change_id}` | GET | Get ML prediction + SHAP + CAB questions |
| `/api/shap/{change_id}` | GET | Get SHAP explanation for a change |
| `/api/dashboard/executive` | GET | Executive KPI dashboard data |
| `/api/dashboard/correlation` | GET | Prediction outcome correlation data |
| `/api/dashboard/heatmap` | GET | Application risk heatmap data |
| `/api/dashboard/ml-metrics` | GET | Model training history |
| `/api/simulation/start` | POST | Start the simulation engine |
| `/api/simulation/stop` | POST | Pause the simulation engine |

---

## Repository Structure

```
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI route handlers
│   │   ├── core/          # Config, logging
│   │   ├── db/            # SQLAlchemy setup, init
│   │   ├── models/        # ORM models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── ml/            # XGBoost, features, training
│   │   ├── simulation/    # App/change/incident generators
│   │   ├── explainability/# SHAP service
│   │   ├── analytics/     # Correlation engine
│   │   ├── services/      # Dashboard, CAB services
│   │   ├── jobs/          # APScheduler jobs
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/         # 5 dashboard pages
│   │   ├── components/    # Reusable UI components
│   │   ├── layouts/       # App layout
│   │   ├── services/      # API client (axios)
│   │   ├── hooks/         # React Query hooks
│   │   └── store/         # Zustand state
│   └── package.json
│
├── docs/
│   ├── architecture/
│   └── executive-demo-guide/
│
└── docker-compose.yml
```

---

## Testing

```bash
# Backend unit + integration tests
cd backend
pytest tests/ -v

# Frontend component tests
cd frontend
npm run test
```

---

## Future Roadmap

- ServiceNow live integration
- LLM copilot for change advisory narratives
- Agentic remediation workflows
- Grafana dashboard integration
- DORA metrics overlay
- Multi-user RBAC + approval workflows
- Real-time CAB augmentation in meetings
