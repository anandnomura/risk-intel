import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any

from app.core.config import settings

DEPLOYMENT_WINDOWS = [
    "Business Hours - Monday",
    "Business Hours - Tuesday",
    "Business Hours - Wednesday",
    "Business Hours - Thursday",
    "Friday PM - High Risk",
    "Weekend - Saturday",
    "Weekend - Sunday",
    "Late Night - Weekday",
    "Emergency - Immediate",
]

CHANGE_DESCRIPTIONS = [
    "Deploy authentication service hotfix for login failures",
    "Database schema migration for customer records table",
    "Infrastructure upgrade — increase container replicas to handle load",
    "Third-party vendor API integration update to v3.2",
    "Security patch deployment — critical CVE-2024-XXXX remediation",
    "Performance optimization — slow query refactoring",
    "Load balancer configuration update for regional failover",
    "Emergency rollback of failed payment gateway deployment",
    "Routine maintenance — TLS certificate renewal",
    "Feature release — new payment gateway integration v2.1",
    "Shared database connection pool refactoring",
    "Network topology change — VPC peering update",
    "CDN cache configuration update",
    "Monitoring agent upgrade to latest stable version",
    "Application server Java version upgrade to 21 LTS",
    "Microservice dependency upgrade — Spring Boot 3.x",
    "Kubernetes cluster node pool scaling",
    "Redis cache eviction policy update",
    "API rate limiting configuration change",
    "Scheduled database maintenance — index rebuild",
]

CATEGORIES = ["Infrastructure", "Application", "Database", "Network", "Security", "Vendor"]
ASSIGNMENT_GROUPS = [
    "DevOps Team", "Platform Engineering", "App Team Alpha", "App Team Bravo",
    "Database Team", "Security Team", "Vendor Support", "Site Reliability Engineering",
]

ROLLBACK_PLANS = [
    "No formal rollback plan documented",
    "Manual rollback — restore previous artifact from registry",
    "Rollback tested and validated in staging",
    "Automated rollback with health check validation scripts",
]

TEST_PLANS = [
    "No test plan — emergency deployment",
    "Basic smoke tests only",
    "Regression suite + smoke tests",
    "Full test suite including integration and performance tests",
]

IMPLEMENTATION_PLANS = [
    "Direct deploy with no staged rollout",
    "Phased deployment — canary 10% then full rollout",
    "Blue-green deployment with traffic switching",
    "Feature flag controlled rollout with monitoring checkpoints",
]


def _generate_change_for_app_dict(app: Dict, created_at: datetime) -> Dict[str, Any]:
    criticality = app.get("criticality", 3)
    op_maturity = app.get("operational_maturity", 3)
    vendor_score = app.get("vendor_dependency_score", 2)

    # Emergency probability inversely proportional to maturity
    emergency_prob = max(0.04, 0.28 - (op_maturity * 0.045))
    emergency = random.random() < emergency_prob

    if emergency:
        change_type = "Emergency"
        priority = random.choices(["High", "Critical"], weights=[0.4, 0.6])[0]
        risk = random.choices(["High", "Medium"], weights=[0.7, 0.3])[0]
    else:
        change_type = random.choices(["Normal", "Standard"], weights=[0.6, 0.4])[0]
        priority = random.choices(["Low", "Medium", "High", "Critical"], weights=[0.2, 0.4, 0.3, 0.1])[0]
        risk = random.choices(["Low", "Medium", "High"], weights=[0.4, 0.4, 0.2])[0]

    infra_change = random.random() < 0.28
    db_change = random.random() < 0.22
    schema_change = db_change and random.random() < 0.45
    vendor_dep = random.random() < min(0.6, vendor_score * 0.14)

    release_size = random.randint(1, 4) if emergency else random.randint(1, 10)

    # Test coverage — lower for low maturity and emergency
    base_cov = op_maturity * 0.16
    if emergency:
        base_cov *= 0.35
    if vendor_dep:
        base_cov *= 0.7
    test_coverage = round(min(1.0, max(0.0, base_cov + random.uniform(-0.05, 0.15))), 3)

    obs_score = app.get("observability_score", 3)
    observability_ready = random.random() < (obs_score * 0.17)

    if emergency:
        deployment_window = "Emergency - Immediate"
    elif op_maturity >= 4:
        deployment_window = random.choices(
            DEPLOYMENT_WINDOWS[:7],
            weights=[0.22, 0.22, 0.22, 0.22, 0.06, 0.03, 0.03],
        )[0]
    else:
        deployment_window = random.choice(DEPLOYMENT_WINDOWS)

    rollback_weights = [0.05, 0.3, 0.45, 0.2] if not emergency else [0.3, 0.4, 0.2, 0.1]
    impl_weights = [0.1, 0.35, 0.3, 0.25] if op_maturity >= 3 else [0.5, 0.35, 0.1, 0.05]

    return {
        "change_id": f"CHG{uuid.uuid4().hex[:8].upper()}",
        "app_id": app["app_id"],
        "short_description": random.choice(CHANGE_DESCRIPTIONS),
        "category": random.choices(CATEGORIES, weights=[0.28, 0.35, 0.15, 0.08, 0.07, 0.07])[0],
        "type": change_type,
        "priority": priority,
        "risk": risk,
        "assignment_group": random.choice(ASSIGNMENT_GROUPS),
        "implementation_plan": random.choices(IMPLEMENTATION_PLANS, weights=impl_weights)[0],
        "rollback_plan": random.choices(ROLLBACK_PLANS, weights=rollback_weights)[0],
        "test_plan": random.choices(TEST_PLANS, weights=[0.05, 0.3, 0.45, 0.2])[0],
        "emergency_change": emergency,
        "infra_change": infra_change,
        "db_change": db_change,
        "schema_change": schema_change,
        "vendor_dependency": vendor_dep,
        "deployment_window": deployment_window,
        "release_size": release_size,
        "test_coverage_score": test_coverage,
        "observability_ready": observability_ready,
        "predicted_risk_score": None,
        "predicted_risk_category": None,
        "predicted_incident_probability": None,
        "predicted_rca_category": None,
        "ml_confidence": None,
        "created_at": created_at,
    }


def generate_historical_changes(apps: list, db, count: int = None) -> List[Any]:
    """Generate and persist historical change tickets."""
    from app.models.models import ChangeTicket

    if count is None:
        count = settings.HISTORICAL_CHANGES_COUNT

    app_dicts = [
        {
            "app_id": a.app_id,
            "criticality": a.criticality,
            "operational_maturity": a.operational_maturity,
            "observability_score": a.observability_score,
            "support_maturity": a.support_maturity,
            "deployment_frequency": a.deployment_frequency,
            "vendor_dependency_score": a.vendor_dependency_score,
            "shared_infrastructure": a.shared_infrastructure,
        }
        for a in apps
    ]

    # Weight app selection by deployment_frequency
    weights = [a["deployment_frequency"] for a in app_dicts]

    changes = []
    now = datetime.utcnow()
    batch_size = 500

    for i in range(count):
        app = random.choices(app_dicts, weights=weights, k=1)[0]
        days_ago = random.randint(0, 730)
        created_at = now - timedelta(days=days_ago, hours=random.randint(0, 23))
        change = _generate_change_for_app_dict(app, created_at)
        changes.append(ChangeTicket(**change))

        if len(changes) >= batch_size:
            db.bulk_save_objects(changes)
            db.commit()
            changes = []

    if changes:
        db.bulk_save_objects(changes)
        db.commit()

    return db.query(ChangeTicket).all()


def generate_single_change(app, db) -> Any:
    """Generate a single new change ticket with ML prediction applied."""
    from app.models.models import ChangeTicket, Application
    from app.ml.model import predict

    app_dict = {
        "app_id": app.app_id,
        "criticality": app.criticality,
        "operational_maturity": app.operational_maturity,
        "observability_score": app.observability_score,
        "support_maturity": app.support_maturity,
        "deployment_frequency": app.deployment_frequency,
        "vendor_dependency_score": app.vendor_dependency_score,
        "shared_infrastructure": app.shared_infrastructure,
    }

    change_data = _generate_change_for_app_dict(app_dict, datetime.utcnow())

    # Run ML prediction
    from app.models.models import Incident
    prior_incidents = db.query(Incident).filter(Incident.app_id == app.app_id).count()
    mttr_avg = 0.0
    incs = db.query(Incident).filter(Incident.app_id == app.app_id).all()
    if incs:
        mttr_avg = sum(i.mttr_minutes or 0 for i in incs) / len(incs)

    # Create a simple object for predict()
    class _C:
        pass
    c = _C()
    for k, v in change_data.items():
        setattr(c, k, v)

    pred = predict(c, app, prior_incidents, mttr_avg)
    change_data.update({
        "predicted_risk_score": pred["predicted_risk_score"],
        "predicted_risk_category": pred["predicted_risk_category"],
        "predicted_incident_probability": pred["predicted_incident_probability"],
        "predicted_rca_category": pred["predicted_rca_category"],
        "ml_confidence": pred["ml_confidence"],
    })

    ticket = ChangeTicket(**change_data)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket
