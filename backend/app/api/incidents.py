import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import Incident, ChangeTicket, Application
from app.schemas.schemas import IncidentOut
from app.simulation.incident_generator import maybe_generate_incident_for_change

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=List[IncidentOut])
def list_incidents(
    limit: int = Query(50, le=500),
    offset: int = Query(0, ge=0),
    severity: Optional[str] = None,
    app_id: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(Incident)
    if severity:
        q = q.filter(Incident.severity == severity)
    if app_id:
        q = q.filter(Incident.app_id == app_id)
    return q.order_by(Incident.created_at.desc()).offset(offset).limit(limit).all()


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: str, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return inc


@router.post("/generate", response_model=Optional[IncidentOut])
def generate_incident_for_change(change_id: str, db: Session = Depends(get_db)):
    """Manually trigger incident simulation for a given change."""
    change = db.query(ChangeTicket).filter(ChangeTicket.change_id == change_id).first()
    if not change:
        raise HTTPException(status_code=404, detail="Change not found")
    app = db.query(Application).filter(Application.app_id == change.app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    inc = maybe_generate_incident_for_change(change, app, db)
    if inc is None:
        return None
    logger.info("Generated incident %s for change %s (rca=%s)", inc.incident_id, change_id, inc.root_cause_category)
    return inc
