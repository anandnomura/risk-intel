# Backend — Release Risk Intelligence Platform

## Quick Start

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server (auto-seeds DB and trains model on first run)
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/api/docs

---

## Auto-Initialisation Sequence

On first startup with an empty database:

1. Database schema created (SQLite + SQLAlchemy)
2. 25 enterprise applications seeded
3. 10,000 historical change tickets generated
4. ~2,000 incidents generated (probabilistic)
5. XGBoost model trained on historical data
6. Live simulation starts (new change every 45s)
7. Model retraining scheduled (every 60 min)

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./data/risk_intelligence.db` | Database path |
| `ML_MODEL_PATH` | `./ml_models` | Where model files are stored |
| `SIMULATION_INTERVAL_SECONDS` | `45` | Seconds between simulation ticks |
| `RETRAINING_INTERVAL_MINUTES` | `60` | Minutes between model retrains |
| `HISTORICAL_CHANGES_COUNT` | `10000` | Seed volume |

---

## Running Tests

```bash
pytest tests/ -v --tb=short
```

Test coverage:
- `test_api.py` — HTTP endpoint tests (health, CRUD, 404s)
- `test_ml.py` — Feature engineering unit tests
- `test_simulation.py` — Generator probability and output tests

---

## ML Model Details

**File**: `app/ml/model.py`, `app/ml/training.py`

- Algorithm: `XGBClassifier` (multiclass, 9 RCA classes)
- Features: 18 features from change ticket + app profile
- SHAP: `shap.TreeExplainer` with per-prediction explanations
- Saved: `ml_models/xgb_risk_model.joblib`

**Manual retrain**:
```python
from app.db.database import SessionLocal
from app.ml.training import retrain_model
db = SessionLocal()
retrain_model(db)
```

---

## Simulation Controls

Via API:
```
POST /api/simulation/start   → resume live simulation
POST /api/simulation/stop    → pause simulation
POST /api/simulation/reset   → purge all data and re-seed
GET  /api/simulation/status  → check running state
```

---

## Directory Structure

```
app/
├── api/              Route handlers (apps, changes, incidents, predictions, shap, dashboard, simulation)
├── core/             Config (pydantic-settings) + structured logging
├── db/               SQLAlchemy engine, session, init_db seeding pipeline
├── models/           SQLAlchemy ORM (Application, ChangeTicket, Incident, PredictionOutcome, ModelTrainingHistory)
├── schemas/          Pydantic I/O schemas
├── ml/               Feature engineering, XGBoost model, training workflow
├── simulation/       App generator, change generator, incident probability engine
├── explainability/   SHAP TreeExplainer service
├── analytics/        Prediction-vs-actual correlation
├── services/         Dashboard aggregation, CAB question generation
├── jobs/             APScheduler (simulation tick + retraining)
└── main.py           FastAPI app with lifespan startup
```
