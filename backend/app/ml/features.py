from typing import Dict, Any
import numpy as np

FEATURE_NAMES = [
    "criticality",
    "operational_maturity",
    "observability_score",
    "support_maturity",
    "deployment_frequency",
    "vendor_dependency_score",
    "shared_infrastructure",
    "emergency_change",
    "infra_change",
    "db_change",
    "schema_change",
    "vendor_dependency",
    "release_size",
    "test_coverage_score",
    "observability_ready",
    "deployment_window_risk",
    "prior_incident_count",
    "prior_avg_mttr",
]

RCA_CLASSES = [
    "NO_INCIDENT",
    "CONFIGURATION_ERROR",
    "TESTING_GAP",
    "INFRA_FAILURE",
    "VENDOR_DEPENDENCY",
    "MONITORING_GAP",
    "DB_SCHEMA_ISSUE",
    "ROLLBACK_FAILURE",
    "CAPACITY_ISSUE",
]

DEPLOYMENT_WINDOW_RISK = {
    "Business Hours - Monday": 0,
    "Business Hours - Tuesday": 0,
    "Business Hours - Wednesday": 0,
    "Business Hours - Thursday": 0,
    "Friday PM - High Risk": 2,
    "Weekend - Saturday": 1,
    "Weekend - Sunday": 1,
    "Late Night - Weekday": 1,
    "Emergency - Immediate": 2,
}


def get_window_risk(window: str) -> int:
    return DEPLOYMENT_WINDOW_RISK.get(window, 1)


def extract_features(change: Any, app: Any, prior_incident_count: int = 0, prior_avg_mttr: float = 0.0) -> np.ndarray:
    """Extract feature vector from change ticket + app profile."""
    return np.array([
        app.criticality,
        app.operational_maturity,
        app.observability_score,
        app.support_maturity,
        app.deployment_frequency,
        app.vendor_dependency_score,
        1 if app.shared_infrastructure else 0,
        1 if change.emergency_change else 0,
        1 if change.infra_change else 0,
        1 if change.db_change else 0,
        1 if change.schema_change else 0,
        1 if change.vendor_dependency else 0,
        change.release_size or 5,
        change.test_coverage_score or 0.5,
        1 if change.observability_ready else 0,
        get_window_risk(change.deployment_window or "Business Hours - Monday"),
        min(prior_incident_count, 20),
        min(prior_avg_mttr, 500.0),
    ], dtype=np.float32)


def extract_features_from_dict(change: Dict, app: Dict, prior_incident_count: int = 0, prior_avg_mttr: float = 0.0) -> np.ndarray:
    """Extract feature vector from plain dicts (used during seeding)."""
    return np.array([
        app.get("criticality", 3),
        app.get("operational_maturity", 3),
        app.get("observability_score", 3),
        app.get("support_maturity", 3),
        app.get("deployment_frequency", 3),
        app.get("vendor_dependency_score", 2),
        1 if app.get("shared_infrastructure", False) else 0,
        1 if change.get("emergency_change", False) else 0,
        1 if change.get("infra_change", False) else 0,
        1 if change.get("db_change", False) else 0,
        1 if change.get("schema_change", False) else 0,
        1 if change.get("vendor_dependency", False) else 0,
        change.get("release_size", 5),
        change.get("test_coverage_score", 0.5),
        1 if change.get("observability_ready", False) else 0,
        get_window_risk(change.get("deployment_window", "Business Hours - Monday")),
        min(prior_incident_count, 20),
        min(prior_avg_mttr, 500.0),
    ], dtype=np.float32)
