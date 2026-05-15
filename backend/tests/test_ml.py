import numpy as np
import pytest
from app.ml.features import FEATURE_NAMES, RCA_CLASSES, extract_features_from_dict, get_window_risk


def _dummy_change(**overrides):
    base = {
        "emergency_change": False,
        "infra_change": False,
        "db_change": False,
        "schema_change": False,
        "vendor_dependency": False,
        "release_size": 3,
        "test_coverage_score": 0.8,
        "observability_ready": True,
        "deployment_window": "Business Hours - Monday",
    }
    base.update(overrides)
    return base


def _dummy_app(**overrides):
    base = {
        "criticality": 3,
        "operational_maturity": 4,
        "observability_score": 4,
        "support_maturity": 4,
        "deployment_frequency": 3,
        "vendor_dependency_score": 2,
        "shared_infrastructure": False,
    }
    base.update(overrides)
    return base


def test_feature_vector_length():
    features = extract_features_from_dict(_dummy_change(), _dummy_app())
    assert len(features) == len(FEATURE_NAMES)


def test_feature_vector_dtype():
    features = extract_features_from_dict(_dummy_change(), _dummy_app())
    assert features.dtype == np.float32


def test_rca_classes_count():
    assert len(RCA_CLASSES) == 9
    assert "NO_INCIDENT" in RCA_CLASSES


def test_window_risk_friday():
    assert get_window_risk("Friday PM - High Risk") == 2


def test_window_risk_business_hours():
    assert get_window_risk("Business Hours - Monday") == 0


def test_window_risk_emergency():
    assert get_window_risk("Emergency - Immediate") == 2


def test_emergency_flag_in_features():
    normal = extract_features_from_dict(_dummy_change(emergency_change=False), _dummy_app())
    emergency = extract_features_from_dict(_dummy_change(emergency_change=True), _dummy_app())
    emergency_idx = FEATURE_NAMES.index("emergency_change")
    assert normal[emergency_idx] == 0.0
    assert emergency[emergency_idx] == 1.0


def test_test_coverage_in_features():
    high_cov = extract_features_from_dict(_dummy_change(test_coverage_score=0.9), _dummy_app())
    low_cov = extract_features_from_dict(_dummy_change(test_coverage_score=0.1), _dummy_app())
    cov_idx = FEATURE_NAMES.index("test_coverage_score")
    assert high_cov[cov_idx] > low_cov[cov_idx]


def test_prior_incident_capped():
    features = extract_features_from_dict(_dummy_change(), _dummy_app(), prior_incident_count=100)
    prior_idx = FEATURE_NAMES.index("prior_incident_count")
    assert features[prior_idx] <= 20.0
