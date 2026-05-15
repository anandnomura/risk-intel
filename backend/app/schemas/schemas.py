from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


# ─── Application ──────────────────────────────────────────────────────────────

class ApplicationBase(BaseModel):
    app_name: str
    business_unit: str
    app_tier: str
    criticality: int
    operational_maturity: int
    observability_score: int
    support_maturity: int
    deployment_frequency: int
    vendor_dependency_score: int
    shared_infrastructure: bool


class ApplicationOut(ApplicationBase):
    app_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Change Ticket ─────────────────────────────────────────────────────────────

class ChangeTicketOut(BaseModel):
    change_id: str
    app_id: str
    short_description: Optional[str]
    category: Optional[str]
    type: Optional[str]
    priority: Optional[str]
    risk: Optional[str]
    assignment_group: Optional[str]
    implementation_plan: Optional[str]
    rollback_plan: Optional[str]
    test_plan: Optional[str]
    emergency_change: bool
    infra_change: bool
    db_change: bool
    schema_change: bool
    vendor_dependency: bool
    deployment_window: Optional[str]
    release_size: Optional[int]
    test_coverage_score: Optional[float]
    observability_ready: bool
    predicted_risk_score: Optional[float]
    predicted_risk_category: Optional[str]
    predicted_incident_probability: Optional[float]
    predicted_rca_category: Optional[str]
    ml_confidence: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Incident ─────────────────────────────────────────────────────────────────

class IncidentOut(BaseModel):
    incident_id: str
    linked_change_id: Optional[str]
    app_id: str
    severity: Optional[str]
    impact: Optional[str]
    urgency: Optional[str]
    root_cause_category: Optional[str]
    outage_minutes: Optional[int]
    rollback_executed: bool
    developer_pulled_in: bool
    mttr_minutes: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Prediction Outcome ───────────────────────────────────────────────────────

class PredictionOutcomeOut(BaseModel):
    prediction_id: str
    change_id: str
    predicted_category: Optional[str]
    actual_rca_category: Optional[str]
    prediction_correct: Optional[bool]
    false_positive: Optional[bool]
    false_negative: Optional[bool]
    shap_summary: Optional[str]
    model_version: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── ML Prediction Request/Response ──────────────────────────────────────────

class PredictionResponse(BaseModel):
    change_id: str
    predicted_risk_score: float
    predicted_risk_category: str
    predicted_incident_probability: float
    predicted_rca_category: str
    ml_confidence: float
    shap_factors: List[dict]
    cab_questions: List[str]


# ─── SHAP Response ────────────────────────────────────────────────────────────

class SHAPResponse(BaseModel):
    change_id: str
    feature_importances: List[dict]
    top_risk_factors: List[str]
    human_explanation: str
    model_version: str


# ─── Dashboard ────────────────────────────────────────────────────────────────

class ExecutiveDashboard(BaseModel):
    total_releases: int
    change_success_rate: float
    predicted_high_risk: int
    incident_count_30d: int
    avg_mttr_minutes: float
    model_accuracy: float
    operational_stability_score: float
    developer_hours_saved: float
    risk_trend: List[dict]
    incident_trend: List[dict]
    top_risky_apps: List[dict]


class CorrelationDashboard(BaseModel):
    total_predictions: int
    correct_predictions: int
    accuracy: float
    false_positive_rate: float
    false_negative_rate: float
    rca_distribution: List[dict]
    recent_outcomes: List[dict]
    accuracy_trend: List[dict]


class HeatmapData(BaseModel):
    apps: List[dict]


# ─── Model Training History ───────────────────────────────────────────────────

class ModelTrainingHistoryOut(BaseModel):
    training_id: str
    model_version: str
    training_accuracy: float
    precision_score: float
    recall_score: float
    f1_score: float
    shap_top_features: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Simulation ───────────────────────────────────────────────────────────────

class SimulationStatus(BaseModel):
    running: bool
    message: str
