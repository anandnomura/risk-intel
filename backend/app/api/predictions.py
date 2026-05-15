import json
import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import ChangeTicket, Application, Incident, PredictionOutcome
from app.schemas.schemas import PredictionResponse
from app.ml.model import predict
from app.explainability.shap_service import explain_prediction, generate_shap_summary_json
from app.services.cab_service import generate_cab_questions

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{change_id}", response_model=PredictionResponse)
def get_prediction(change_id: str, db: Session = Depends(get_db)):
    change = db.query(ChangeTicket).filter(ChangeTicket.change_id == change_id).first()
    if not change:
        raise HTTPException(status_code=404, detail="Change not found")

    app = db.query(Application).filter(Application.app_id == change.app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    incidents = db.query(Incident).filter(Incident.app_id == change.app_id).all()
    prior_count = len(incidents)
    avg_mttr = sum(i.mttr_minutes or 0 for i in incidents) / max(prior_count, 1)

    pred = predict(change, app, prior_count, avg_mttr)

    # Save/update prediction on the change ticket
    if not change.predicted_risk_score:
        change.predicted_risk_score = pred["predicted_risk_score"]
        change.predicted_risk_category = pred["predicted_risk_category"]
        change.predicted_incident_probability = pred["predicted_incident_probability"]
        change.predicted_rca_category = pred["predicted_rca_category"]
        change.ml_confidence = pred["ml_confidence"]

        # Record prediction outcome (actual RCA TBD when incident occurs)
        linked_incident = db.query(Incident).filter(
            Incident.linked_change_id == change.change_id
        ).first()
        shap_json = generate_shap_summary_json(pred.get("feature_values", []))

        outcome = PredictionOutcome(
            prediction_id=str(uuid.uuid4()),
            change_id=change.change_id,
            predicted_category=pred["predicted_rca_category"],
            actual_rca_category=linked_incident.root_cause_category if linked_incident else None,
            prediction_correct=(
                pred["predicted_rca_category"] == linked_incident.root_cause_category
                if linked_incident else None
            ),
            false_positive=(
                pred["predicted_rca_category"] != "NO_INCIDENT" and linked_incident is None
            ) if linked_incident is None else False,
            false_negative=(
                pred["predicted_rca_category"] == "NO_INCIDENT" and linked_incident is not None
            ) if linked_incident else False,
            shap_summary=shap_json,
            model_version=pred.get("model_version", "unknown"),
            created_at=datetime.utcnow(),
        )
        db.add(outcome)
        db.commit()

    # SHAP explainability
    feature_values = pred.get("feature_values", [0.0] * 18)
    shap_result = explain_prediction(feature_values)

    change_dict = {
        "rollback_plan": change.rollback_plan or "",
        "schema_change": change.schema_change,
        "emergency_change": change.emergency_change,
        "test_coverage_score": change.test_coverage_score or 0.5,
        "vendor_dependency": change.vendor_dependency,
        "infra_change": change.infra_change,
        "observability_ready": change.observability_ready,
        "deployment_window": change.deployment_window or "",
        "release_size": change.release_size or 5,
        "shared_infrastructure": app.shared_infrastructure,
        "db_change": change.db_change,
    }
    cab_questions = generate_cab_questions(
        change_dict,
        shap_factors=shap_result["top_risk_factors"],
        risk_category=pred["predicted_risk_category"],
    )

    return PredictionResponse(
        change_id=change_id,
        predicted_risk_score=pred["predicted_risk_score"],
        predicted_risk_category=pred["predicted_risk_category"],
        predicted_incident_probability=pred["predicted_incident_probability"],
        predicted_rca_category=pred["predicted_rca_category"],
        ml_confidence=pred["ml_confidence"],
        shap_factors=shap_result["feature_importances"][:8],
        cab_questions=cab_questions,
    )
