import datetime
import uuid
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text

from app.db.database import Base


class Application(Base):
    __tablename__ = "applications"

    app_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    app_name = Column(String, nullable=False)
    business_unit = Column(String)
    app_tier = Column(String)
    criticality = Column(Integer)
    operational_maturity = Column(Integer)
    observability_score = Column(Integer)
    support_maturity = Column(Integer)
    deployment_frequency = Column(Integer)
    vendor_dependency_score = Column(Integer)
    shared_infrastructure = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class ChangeTicket(Base):
    __tablename__ = "change_tickets_info"

    change_id = Column(String, primary_key=True)
    app_id = Column(String, nullable=False)
    short_description = Column(String)
    category = Column(String)
    type = Column(String)
    priority = Column(String)
    risk = Column(String)
    assignment_group = Column(String)
    implementation_plan = Column(Text)
    rollback_plan = Column(Text)
    test_plan = Column(Text)
    emergency_change = Column(Boolean, default=False)
    infra_change = Column(Boolean, default=False)
    db_change = Column(Boolean, default=False)
    schema_change = Column(Boolean, default=False)
    vendor_dependency = Column(Boolean, default=False)
    deployment_window = Column(String)
    release_size = Column(Integer)
    test_coverage_score = Column(Float)
    observability_ready = Column(Boolean, default=False)
    predicted_risk_score = Column(Float, nullable=True)
    predicted_risk_category = Column(String, nullable=True)
    predicted_incident_probability = Column(Float, nullable=True)
    predicted_rca_category = Column(String, nullable=True)
    ml_confidence = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Incident(Base):
    __tablename__ = "incident_info"

    incident_id = Column(String, primary_key=True)
    linked_change_id = Column(String, nullable=True)
    app_id = Column(String, nullable=False)
    severity = Column(String)
    impact = Column(String)
    urgency = Column(String)
    root_cause_category = Column(String)
    outage_minutes = Column(Integer)
    rollback_executed = Column(Boolean, default=False)
    developer_pulled_in = Column(Boolean, default=False)
    mttr_minutes = Column(Integer)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class PredictionOutcome(Base):
    __tablename__ = "prediction_outcomes"

    prediction_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    change_id = Column(String, nullable=False)
    predicted_category = Column(String)
    actual_rca_category = Column(String, nullable=True)
    prediction_correct = Column(Boolean, nullable=True)
    false_positive = Column(Boolean, nullable=True)
    false_negative = Column(Boolean, nullable=True)
    shap_summary = Column(Text, nullable=True)
    model_version = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class ModelTrainingHistory(Base):
    __tablename__ = "model_training_history"

    training_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    model_version = Column(String)
    training_accuracy = Column(Float)
    precision_score = Column(Float)
    recall_score = Column(Float)
    f1_score = Column(Float)
    shap_top_features = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
