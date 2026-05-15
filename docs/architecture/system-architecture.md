# System Architecture

## Overview

The Release Risk Intelligence Platform is a three-tier full-stack application built for local self-contained execution. All components run in Docker with a single `docker-compose up` command.

---

## Component Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│                     Browser Client                               │
│                 React 18 + Vite + TypeScript                     │
│                                                                  │
│  ┌──────────────┐ ┌────────────┐ ┌───────────┐ ┌────────────┐  │
│  │  Executive   │ │    CAB     │ │ Incident  │ │    ML      │  │
│  │  Dashboard   │ │  Console   │ │Correlation│ │Explainab.  │  │
│  └──────────────┘ └────────────┘ └───────────┘ └────────────┘  │
│              Material UI + Recharts + React Query                │
└───────────────────────────┬──────────────────────────────────────┘
                            │ HTTP/REST (axios)
                            │ Auto-refresh (15–30s intervals)
┌───────────────────────────▼──────────────────────────────────────┐
│                    FastAPI Backend                                │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    REST API Layer                        │    │
│  │  /api/apps  /api/changes  /api/incidents  /api/shap      │    │
│  │  /api/predictions  /api/dashboard  /api/simulation       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐    │
│  │  Simulation  │  │   ML Engine  │  │  SHAP Explainability│    │
│  │  Engine      │  │  XGBoost     │  │  TreeExplainer      │    │
│  │  (generator) │  │  Classifier  │  │  + Human Phrases    │    │
│  └──────────────┘  └──────────────┘  └────────────────────┘    │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐    │
│  │  CAB Engine  │  │  Dashboard   │  │  Correlation       │    │
│  │  Question    │  │  Aggregation │  │  Analytics         │    │
│  │  Generator   │  │  Service     │  │                    │    │
│  └──────────────┘  └──────────────┘  └────────────────────┘    │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                  APScheduler                             │    │
│  │  simulation_tick (every 45s) | retrain_tick (every 60m) │    │
│  └─────────────────────────────────────────────────────────┘    │
└───────────────────────────┬──────────────────────────────────────┘
                            │ SQLAlchemy ORM
┌───────────────────────────▼──────────────────────────────────────┐
│                    SQLite Database                                │
│                                                                  │
│  applications           change_tickets_info                      │
│  incident_info          prediction_outcomes                      │
│  model_training_history                                          │
└──────────────────────────────────────────────────────────────────┘
```

---

## Data Flow — New Change Ticket

```
1. APScheduler tick (every 45s)
       │
2. Select weighted-random app from Application table
       │
3. Generate change ticket (weighted probabilities by app profile)
       │
4. Extract 18-dimensional feature vector
       │
5. XGBoostClassifier.predict_proba(X)
       │
6. risk_score = 1 - P(NO_INCIDENT)
   incident_probability = 1 - P(NO_INCIDENT)
   predicted_rca = argmax(incident classes)
       │
7. SHAP TreeExplainer → feature contributions
       │
8. CAB Question Generator → governance questions
       │
9. ChangeTicket persisted with predictions
       │
10. Incident probability evaluated
        │
   (if incident) → Incident record created
        │
11. PredictionOutcome recorded (prediction vs actual)
        │
12. Dashboard data updated (auto-refresh by frontend)
```

---

## ML Feature Engineering

| Feature | Source | Type |
|---|---|---|
| criticality | Application | int (1-5) |
| operational_maturity | Application | int (1-5) |
| observability_score | Application | int (1-5) |
| support_maturity | Application | int (1-5) |
| deployment_frequency | Application | int (1-5) |
| vendor_dependency_score | Application | int (1-5) |
| shared_infrastructure | Application | bool |
| emergency_change | ChangeTicket | bool |
| infra_change | ChangeTicket | bool |
| db_change | ChangeTicket | bool |
| schema_change | ChangeTicket | bool |
| vendor_dependency | ChangeTicket | bool |
| release_size | ChangeTicket | int (1-10) |
| test_coverage_score | ChangeTicket | float (0-1) |
| observability_ready | ChangeTicket | bool |
| deployment_window_risk | Derived | int (0-2) |
| prior_incident_count | Derived | int (capped 20) |
| prior_avg_mttr | Derived | float (capped 500) |

---

## RCA Class Mapping

| Class | Triggered By |
|---|---|
| NO_INCIDENT | Low risk, mature app, good coverage |
| CONFIGURATION_ERROR | Emergency changes, low maturity |
| TESTING_GAP | Low test coverage |
| INFRA_FAILURE | Infrastructure changes |
| VENDOR_DEPENDENCY | Vendor-dependent changes |
| MONITORING_GAP | Low observability score |
| DB_SCHEMA_ISSUE | Schema migrations |
| ROLLBACK_FAILURE | Missing rollback plan |
| CAPACITY_ISSUE | Large release size |

---

## Startup Sequence

```
docker-compose up
    │
backend container starts
    │
lifespan() called
    │
initialize_database()
    ├── Create SQLAlchemy tables
    ├── Check Application count
    ├── If empty: seed apps (25)
    │              seed changes (10,000)
    │              seed incidents (~2,000)
    │              train initial XGBoost model
    │              save model to ml_models/
    └── start_scheduler()
           ├── simulation_tick (every 45s)
           └── retrain_tick (every 60min)
```
