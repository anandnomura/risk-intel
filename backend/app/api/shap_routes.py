from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import ChangeTicket, Application, Incident
from app.schemas.schemas import SHAPResponse
from app.ml.model import predict, get_model_version
from app.ml.features import extract_features
from app.explainability.shap_service import explain_prediction

router = APIRouter()


@router.get("/{change_id}", response_model=SHAPResponse)
def get_shap_explanation(change_id: str, db: Session = Depends(get_db)):
    change = db.query(ChangeTicket).filter(ChangeTicket.change_id == change_id).first()
    if not change:
        raise HTTPException(status_code=404, detail="Change not found")

    app = db.query(Application).filter(Application.app_id == change.app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    incidents = db.query(Incident).filter(Incident.app_id == change.app_id).all()
    prior_count = len(incidents)
    avg_mttr = sum(i.mttr_minutes or 0 for i in incidents) / max(prior_count, 1)

    features = extract_features(change, app, prior_count, avg_mttr)
    result = explain_prediction(features.tolist())

    return SHAPResponse(
        change_id=change_id,
        feature_importances=result["feature_importances"],
        top_risk_factors=result["top_risk_factors"],
        human_explanation=result["human_explanation"],
        model_version=result["model_version"],
    )
