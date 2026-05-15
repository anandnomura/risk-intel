import pytest
from app.simulation.app_generator import generate_applications, ENTERPRISE_APPS
from app.simulation.incident_generator import _calc_incident_probability, _determine_rca


def test_generates_25_apps():
    apps = generate_applications()
    assert len(apps) == 25


def test_app_fields_present():
    apps = generate_applications()
    required_fields = [
        "app_id", "app_name", "business_unit", "app_tier",
        "criticality", "operational_maturity", "observability_score",
        "support_maturity", "deployment_frequency", "vendor_dependency_score",
        "shared_infrastructure",
    ]
    for app in apps:
        for f in required_fields:
            assert f in app, f"Missing field {f} in app {app.get('app_name')}"


def test_app_scores_in_range():
    apps = generate_applications()
    for app in apps:
        assert 1 <= app["criticality"] <= 5
        assert 1 <= app["operational_maturity"] <= 5
        assert 1 <= app["observability_score"] <= 5


def test_incident_probability_low_risk():
    change = {
        "emergency_change": False, "infra_change": False, "db_change": False,
        "schema_change": False, "vendor_dependency": False, "release_size": 2,
        "test_coverage_score": 0.9, "observability_ready": True,
        "deployment_window": "Business Hours - Monday",
    }
    app = {"operational_maturity": 5, "observability_score": 5, "criticality": 1, "shared_infrastructure": False}
    prob = _calc_incident_probability(change, app, 0)
    assert prob < 0.25


def test_incident_probability_high_risk():
    change = {
        "emergency_change": True, "infra_change": True, "db_change": True,
        "schema_change": True, "vendor_dependency": True, "release_size": 10,
        "test_coverage_score": 0.1, "observability_ready": False,
        "deployment_window": "Friday PM - High Risk",
    }
    app = {"operational_maturity": 1, "observability_score": 1, "criticality": 5, "shared_infrastructure": True}
    prob = _calc_incident_probability(change, app, 15)
    assert prob > 0.6


def test_rca_schema_change():
    """Schema changes should heavily weight DB_SCHEMA_ISSUE."""
    change = {
        "emergency_change": False, "infra_change": False, "db_change": True,
        "schema_change": True, "vendor_dependency": False, "release_size": 3,
        "test_coverage_score": 0.5, "observability_ready": True,
        "deployment_window": "Business Hours - Monday",
    }
    app = {"operational_maturity": 3, "observability_score": 3, "criticality": 2, "shared_infrastructure": False}

    results = [_determine_rca(change, app) for _ in range(50)]
    count_db = results.count("DB_SCHEMA_ISSUE")
    assert count_db > 15, f"Expected >15 DB_SCHEMA_ISSUE outcomes in 50 runs, got {count_db}"


def test_rca_vendor_change():
    """Vendor dependency changes should heavily weight VENDOR_DEPENDENCY."""
    change = {
        "emergency_change": False, "infra_change": False, "db_change": False,
        "schema_change": False, "vendor_dependency": True, "release_size": 3,
        "test_coverage_score": 0.5, "observability_ready": True,
        "deployment_window": "Business Hours - Monday",
    }
    app = {"operational_maturity": 3, "observability_score": 3, "criticality": 2, "shared_infrastructure": False}

    results = [_determine_rca(change, app) for _ in range(50)]
    count_vendor = results.count("VENDOR_DEPENDENCY")
    assert count_vendor > 15
