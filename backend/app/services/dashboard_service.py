from datetime import datetime, timedelta
from typing import List, Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.models import (
    Application, ChangeTicket, Incident, PredictionOutcome, ModelTrainingHistory
)


def get_executive_dashboard(db: Session) -> Dict[str, Any]:
    now = datetime.utcnow()
    last_30 = now - timedelta(days=30)
    last_90 = now - timedelta(days=90)

    total_releases = db.query(ChangeTicket).count()
    incidents_30d = db.query(Incident).filter(Incident.created_at >= last_30).count()
    predicted_high = db.query(ChangeTicket).filter(
        ChangeTicket.predicted_risk_category == "HIGH"
    ).count()

    # Change success rate (changes without linked incidents / total changes with predictions)
    changes_with_incidents = db.query(func.count(func.distinct(Incident.linked_change_id))).scalar() or 0
    success_rate = round(1.0 - (changes_with_incidents / max(total_releases, 1)), 4)

    # Average MTTR
    mttr_result = db.query(func.avg(Incident.mttr_minutes)).scalar()
    avg_mttr = round(float(mttr_result or 0), 1)

    # Model accuracy from latest training
    latest_training = (
        db.query(ModelTrainingHistory)
        .order_by(ModelTrainingHistory.created_at.desc())
        .first()
    )
    model_accuracy = round(float(latest_training.training_accuracy if latest_training else 0.0), 4)

    # Operational stability = weighted score
    total_apps = db.query(Application).count()
    sev1_count = db.query(Incident).filter(
        Incident.severity == "Sev1", Incident.created_at >= last_30
    ).count()
    stability_score = round(max(0.0, 1.0 - (sev1_count / max(total_apps * 0.5, 1))) * 100, 1)

    # Developer hours saved (assuming each incident avoided = 4 hrs saved)
    outcomes = db.query(PredictionOutcome).filter(
        PredictionOutcome.prediction_correct == True
    ).count()
    dev_hours_saved = round(outcomes * 4.0, 1)

    # Risk trend — last 12 weeks
    risk_trend = []
    for w in range(11, -1, -1):
        wk_start = now - timedelta(weeks=w + 1)
        wk_end = now - timedelta(weeks=w)
        high = db.query(ChangeTicket).filter(
            ChangeTicket.created_at.between(wk_start, wk_end),
            ChangeTicket.predicted_risk_category == "HIGH",
        ).count()
        medium = db.query(ChangeTicket).filter(
            ChangeTicket.created_at.between(wk_start, wk_end),
            ChangeTicket.predicted_risk_category == "MEDIUM",
        ).count()
        low = db.query(ChangeTicket).filter(
            ChangeTicket.created_at.between(wk_start, wk_end),
            ChangeTicket.predicted_risk_category == "LOW",
        ).count()
        risk_trend.append({"week": wk_end.strftime("%b %d"), "high": high, "medium": medium, "low": low})

    # Incident trend — last 12 weeks
    incident_trend = []
    for w in range(11, -1, -1):
        wk_start = now - timedelta(weeks=w + 1)
        wk_end = now - timedelta(weeks=w)
        cnt = db.query(Incident).filter(Incident.created_at.between(wk_start, wk_end)).count()
        incident_trend.append({"week": wk_end.strftime("%b %d"), "count": cnt})

    # Top 5 risky apps by incident count
    top_apps_raw = (
        db.query(Incident.app_id, func.count(Incident.incident_id).label("incidents"))
        .group_by(Incident.app_id)
        .order_by(func.count(Incident.incident_id).desc())
        .limit(5)
        .all()
    )
    app_name_map = {a.app_id: a.app_name for a in db.query(Application).all()}
    top_risky_apps = [
        {"app_name": app_name_map.get(r.app_id, r.app_id), "incident_count": r.incidents}
        for r in top_apps_raw
    ]

    return {
        "total_releases": total_releases,
        "change_success_rate": success_rate,
        "predicted_high_risk": predicted_high,
        "incident_count_30d": incidents_30d,
        "avg_mttr_minutes": avg_mttr,
        "model_accuracy": model_accuracy,
        "operational_stability_score": stability_score,
        "developer_hours_saved": dev_hours_saved,
        "risk_trend": risk_trend,
        "incident_trend": incident_trend,
        "top_risky_apps": top_risky_apps,
    }


def get_correlation_dashboard(db: Session) -> Dict[str, Any]:
    outcomes = db.query(PredictionOutcome).all()
    total = len(outcomes)
    if total == 0:
        return {
            "total_predictions": 0, "correct_predictions": 0, "accuracy": 0.0,
            "false_positive_rate": 0.0, "false_negative_rate": 0.0,
            "rca_distribution": [], "recent_outcomes": [], "accuracy_trend": [],
        }

    correct = sum(1 for o in outcomes if o.prediction_correct)
    fp = sum(1 for o in outcomes if o.false_positive)
    fn = sum(1 for o in outcomes if o.false_negative)

    # RCA distribution of actuals
    from collections import Counter
    rca_counts = Counter(o.actual_rca_category for o in outcomes if o.actual_rca_category)
    rca_distribution = [{"category": k, "count": v} for k, v in rca_counts.most_common()]

    # Recent 20 outcomes
    recent = (
        db.query(PredictionOutcome)
        .order_by(PredictionOutcome.created_at.desc())
        .limit(20)
        .all()
    )
    recent_out = [
        {
            "change_id": o.change_id,
            "predicted": o.predicted_category,
            "actual": o.actual_rca_category,
            "correct": o.prediction_correct,
            "created_at": o.created_at.isoformat(),
        }
        for o in recent
    ]

    # Accuracy trend by month (last 6 months)
    now = datetime.utcnow()
    accuracy_trend = []
    for m in range(5, -1, -1):
        mo_start = (now.replace(day=1) - timedelta(days=m * 30))
        mo_end = mo_start + timedelta(days=30)
        mo_outcomes = [o for o in outcomes if mo_start <= o.created_at < mo_end]
        if mo_outcomes:
            mo_acc = sum(1 for o in mo_outcomes if o.prediction_correct) / len(mo_outcomes)
        else:
            mo_acc = 0.0
        accuracy_trend.append({"month": mo_start.strftime("%b %Y"), "accuracy": round(mo_acc, 4), "count": len(mo_outcomes)})

    return {
        "total_predictions": total,
        "correct_predictions": correct,
        "accuracy": round(correct / max(total, 1), 4),
        "false_positive_rate": round(fp / max(total, 1), 4),
        "false_negative_rate": round(fn / max(total, 1), 4),
        "rca_distribution": rca_distribution,
        "recent_outcomes": recent_out,
        "accuracy_trend": accuracy_trend,
    }


def get_heatmap_data(db: Session) -> Dict[str, Any]:
    apps = db.query(Application).all()
    app_incident_map: Dict[str, int] = {}
    app_sev1_map: Dict[str, int] = {}

    for inc in db.query(Incident).all():
        app_incident_map[inc.app_id] = app_incident_map.get(inc.app_id, 0) + 1
        if inc.severity == "Sev1":
            app_sev1_map[inc.app_id] = app_sev1_map.get(inc.app_id, 0) + 1

    app_risk_map: Dict[str, float] = {}
    for ct in db.query(ChangeTicket).filter(ChangeTicket.predicted_risk_score.isnot(None)).all():
        prev = app_risk_map.get(ct.app_id)
        score = ct.predicted_risk_score or 0.0
        app_risk_map[ct.app_id] = max(prev or 0.0, score)

    result = []
    for a in apps:
        result.append({
            "app_id": a.app_id,
            "app_name": a.app_name,
            "business_unit": a.business_unit,
            "app_tier": a.app_tier,
            "criticality": a.criticality,
            "operational_maturity": a.operational_maturity,
            "observability_score": a.observability_score,
            "incident_count": app_incident_map.get(a.app_id, 0),
            "sev1_count": app_sev1_map.get(a.app_id, 0),
            "max_risk_score": round(app_risk_map.get(a.app_id, 0.0), 4),
        })

    return {"apps": result}


def get_ml_metrics(db: Session) -> Dict[str, Any]:
    history = (
        db.query(ModelTrainingHistory)
        .order_by(ModelTrainingHistory.created_at.desc())
        .limit(10)
        .all()
    )
    return {
        "training_history": [
            {
                "model_version": h.model_version,
                "training_accuracy": h.training_accuracy,
                "precision_score": h.precision_score,
                "recall_score": h.recall_score,
                "f1_score": h.f1_score,
                "shap_top_features": h.shap_top_features,
                "created_at": h.created_at.isoformat(),
            }
            for h in history
        ]
    }
