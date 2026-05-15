import random
import uuid
from datetime import datetime, timedelta
from typing import Any, List, Optional, Dict

from app.core.config import settings
from app.ml.features import RCA_CLASSES

SEVERITIES = ["Sev1", "Sev2", "Sev3", "Sev4"]
IMPACTS = ["High", "Medium", "Low"]
URGENCIES = ["High", "Medium", "Low"]

RCA_INCIDENT_CLASSES = [c for c in RCA_CLASSES if c != "NO_INCIDENT"]


def _calc_incident_probability(change: Dict, app: Dict, prior_incident_count: int) -> float:
    """Compute probability that a change leads to an incident."""
    base = 0.10

    # App-level risk
    mat_risk = (5 - app.get("operational_maturity", 3)) * 0.04
    obs_risk = (5 - app.get("observability_score", 3)) * 0.025
    crit_bonus = app.get("criticality", 3) * 0.01
    shared_risk = 0.04 if app.get("shared_infrastructure", False) else 0.0

    # Change-level risk
    emergency = 0.22 if change.get("emergency_change", False) else 0.0
    infra = 0.08 if change.get("infra_change", False) else 0.0
    db_r = 0.07 if change.get("db_change", False) else 0.0
    schema = 0.12 if change.get("schema_change", False) else 0.0
    vendor = 0.06 if change.get("vendor_dependency", False) else 0.0
    size_risk = (change.get("release_size", 5) - 1) * 0.008
    test_risk = (1.0 - change.get("test_coverage_score", 0.5)) * 0.10
    obs_ready_adj = -0.06 if change.get("observability_ready", False) else 0.05

    # Deployment window
    window = change.get("deployment_window", "Business Hours - Monday")
    window_risk_map = {
        "Friday PM - High Risk": 0.10,
        "Weekend - Saturday": 0.07,
        "Weekend - Sunday": 0.07,
        "Late Night - Weekday": 0.07,
        "Emergency - Immediate": 0.12,
    }
    window_r = window_risk_map.get(window, 0.0)

    # Prior history
    prior_risk = min(prior_incident_count * 0.015, 0.12)

    total = (base + mat_risk + obs_risk + crit_bonus + shared_risk + emergency +
             infra + db_r + schema + vendor + size_risk + test_risk +
             obs_ready_adj + window_r + prior_risk)
    return round(min(0.92, max(0.03, total)), 4)


def _determine_rca(change: Dict, app: Dict) -> str:
    """Determine the most likely RCA category based on change characteristics."""
    weights: Dict[str, float] = {
        "CONFIGURATION_ERROR": 3.0,
        "TESTING_GAP": 2.0,
        "INFRA_FAILURE": 1.5,
        "VENDOR_DEPENDENCY": 1.5,
        "MONITORING_GAP": 1.5,
        "DB_SCHEMA_ISSUE": 1.0,
        "ROLLBACK_FAILURE": 1.0,
        "CAPACITY_ISSUE": 1.0,
    }

    if change.get("emergency_change"):
        weights["CONFIGURATION_ERROR"] += 4.0
        weights["ROLLBACK_FAILURE"] += 2.0
    if change.get("schema_change"):
        weights["DB_SCHEMA_ISSUE"] += 5.0
    if change.get("db_change"):
        weights["DB_SCHEMA_ISSUE"] += 2.0
    if change.get("vendor_dependency"):
        weights["VENDOR_DEPENDENCY"] += 5.0
    if change.get("infra_change"):
        weights["INFRA_FAILURE"] += 4.0
    if change.get("test_coverage_score", 0.5) < 0.4:
        weights["TESTING_GAP"] += 4.0
    if not change.get("observability_ready", False):
        weights["MONITORING_GAP"] += 3.0
    if app.get("observability_score", 3) <= 2:
        weights["MONITORING_GAP"] += 2.0
    if change.get("release_size", 5) >= 8:
        weights["CAPACITY_ISSUE"] += 2.0
        weights["CONFIGURATION_ERROR"] += 1.0
    if app.get("operational_maturity", 3) <= 2:
        weights["ROLLBACK_FAILURE"] += 2.0
        weights["TESTING_GAP"] += 1.0

    classes = list(weights.keys())
    wts = [weights[c] for c in classes]
    return random.choices(classes, weights=wts, k=1)[0]


def _incident_severity(rca: str, app_criticality: int) -> tuple:
    """Determine severity, impact, urgency based on RCA and app criticality."""
    high_impact_rcas = {"DB_SCHEMA_ISSUE", "INFRA_FAILURE", "ROLLBACK_FAILURE"}
    base_sev_weights = [0.15, 0.35, 0.35, 0.15]

    if app_criticality >= 4:
        base_sev_weights = [0.30, 0.40, 0.20, 0.10]
    if rca in high_impact_rcas:
        base_sev_weights = [0.40, 0.40, 0.15, 0.05]

    sev = random.choices(SEVERITIES, weights=base_sev_weights)[0]
    impact = "High" if sev in ("Sev1", "Sev2") else random.choice(["Medium", "Low"])
    urgency = "High" if sev == "Sev1" else random.choices(["High", "Medium", "Low"], weights=[0.3, 0.5, 0.2])[0]
    return sev, impact, urgency


def _compute_mttr(rca: str, rollback_executed: bool, dev_pulled: bool, app: Dict) -> int:
    base = {
        "CONFIGURATION_ERROR": 45,
        "TESTING_GAP": 90,
        "INFRA_FAILURE": 120,
        "VENDOR_DEPENDENCY": 180,
        "MONITORING_GAP": 60,
        "DB_SCHEMA_ISSUE": 150,
        "ROLLBACK_FAILURE": 200,
        "CAPACITY_ISSUE": 75,
    }.get(rca, 60)

    # Low maturity increases MTTR
    maturity_factor = 1.0 + (4 - app.get("operational_maturity", 3)) * 0.15
    rollback_adj = 0.6 if rollback_executed else 1.0
    dev_adj = 0.85 if dev_pulled else 1.0

    mttr = int(base * maturity_factor * rollback_adj * dev_adj * random.uniform(0.7, 1.5))
    return max(5, min(720, mttr))


def generate_historical_incidents(changes: list, apps: list, db) -> List[Any]:
    """For each historical change, probabilistically generate an incident."""
    from app.models.models import Incident

    app_map = {a.app_id: a for a in apps}
    incidents = []
    batch_size = 200

    app_dict_map = {
        a.app_id: {
            "operational_maturity": a.operational_maturity,
            "observability_score": a.observability_score,
            "criticality": a.criticality,
            "shared_infrastructure": a.shared_infrastructure,
        }
        for a in apps
    }

    # Track running incident count per app for prior history calculation
    app_incident_count: Dict[str, int] = {}

    # Sort changes by created_at so prior counts are accurate
    sorted_changes = sorted(changes, key=lambda c: c.created_at)

    for change in sorted_changes:
        app_d = app_dict_map.get(change.app_id, {})
        prior_count = app_incident_count.get(change.app_id, 0)

        change_dict = {
            "emergency_change": change.emergency_change,
            "infra_change": change.infra_change,
            "db_change": change.db_change,
            "schema_change": change.schema_change,
            "vendor_dependency": change.vendor_dependency,
            "release_size": change.release_size,
            "test_coverage_score": change.test_coverage_score,
            "observability_ready": change.observability_ready,
            "deployment_window": change.deployment_window,
        }

        prob = _calc_incident_probability(change_dict, app_d, prior_count)

        if random.random() < prob:
            rca = _determine_rca(change_dict, app_d)
            criticality = app_d.get("criticality", 3)
            sev, impact, urgency = _incident_severity(rca, criticality)
            rollback = random.random() < 0.45
            dev_pulled = sev in ("Sev1", "Sev2") or random.random() < 0.25
            mttr = _compute_mttr(rca, rollback, dev_pulled, app_d)
            outage = int(mttr * random.uniform(0.3, 0.7))

            inc_time = change.created_at + timedelta(hours=random.randint(1, 72))
            inc = Incident(
                incident_id=f"INC{uuid.uuid4().hex[:8].upper()}",
                linked_change_id=change.change_id,
                app_id=change.app_id,
                severity=sev,
                impact=impact,
                urgency=urgency,
                root_cause_category=rca,
                outage_minutes=outage,
                rollback_executed=rollback,
                developer_pulled_in=dev_pulled,
                mttr_minutes=mttr,
                created_at=inc_time,
            )
            incidents.append(inc)
            app_incident_count[change.app_id] = prior_count + 1

            if len(incidents) >= batch_size:
                db.bulk_save_objects(incidents)
                db.commit()
                incidents = []

    if incidents:
        db.bulk_save_objects(incidents)
        db.commit()

    return db.query(Incident).all()


def maybe_generate_incident_for_change(change, app, db) -> Optional[Any]:
    """Generate an incident for a newly deployed change (live simulation)."""
    from app.models.models import Incident

    app_dict = {
        "operational_maturity": app.operational_maturity,
        "observability_score": app.observability_score,
        "criticality": app.criticality,
        "shared_infrastructure": app.shared_infrastructure,
    }
    change_dict = {
        "emergency_change": change.emergency_change,
        "infra_change": change.infra_change,
        "db_change": change.db_change,
        "schema_change": change.schema_change,
        "vendor_dependency": change.vendor_dependency,
        "release_size": change.release_size,
        "test_coverage_score": change.test_coverage_score,
        "observability_ready": change.observability_ready,
        "deployment_window": change.deployment_window,
    }

    prior_count = db.query(Incident).filter(Incident.app_id == app.app_id).count()
    prob = _calc_incident_probability(change_dict, app_dict, prior_count)

    if random.random() >= prob:
        return None

    rca = _determine_rca(change_dict, app_dict)
    sev, impact, urgency = _incident_severity(rca, app.criticality)
    rollback = random.random() < 0.45
    dev_pulled = sev in ("Sev1", "Sev2") or random.random() < 0.25
    mttr = _compute_mttr(rca, rollback, dev_pulled, app_dict)

    inc = Incident(
        incident_id=f"INC{uuid.uuid4().hex[:8].upper()}",
        linked_change_id=change.change_id,
        app_id=change.app_id,
        severity=sev,
        impact=impact,
        urgency=urgency,
        root_cause_category=rca,
        outage_minutes=int(mttr * random.uniform(0.3, 0.7)),
        rollback_executed=rollback,
        developer_pulled_in=dev_pulled,
        mttr_minutes=mttr,
        created_at=datetime.utcnow(),
    )
    db.add(inc)
    db.commit()
    db.refresh(inc)
    return inc
