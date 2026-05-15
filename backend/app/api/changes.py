import logging
import random
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import ChangeTicket, Application, Incident
from app.schemas.schemas import ChangeTicketOut
from app.simulation.change_generator import generate_single_change

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=List[ChangeTicketOut])
def list_changes(
    limit: int = Query(50, le=500),
    offset: int = Query(0, ge=0),
    risk_category: Optional[str] = None,
    app_id: Optional[str] = None,
    db: Session = Depends(get_db),
):
    q = db.query(ChangeTicket)
    if risk_category:
        q = q.filter(ChangeTicket.predicted_risk_category == risk_category.upper())
    if app_id:
        q = q.filter(ChangeTicket.app_id == app_id)
    return q.order_by(ChangeTicket.created_at.desc()).offset(offset).limit(limit).all()


@router.get("/{change_id}", response_model=ChangeTicketOut)
def get_change(change_id: str, db: Session = Depends(get_db)):
    ct = db.query(ChangeTicket).filter(ChangeTicket.change_id == change_id).first()
    if not ct:
        raise HTTPException(status_code=404, detail="Change ticket not found")
    return ct


@router.post("/generate", response_model=ChangeTicketOut)
def generate_change(app_id: Optional[str] = None, db: Session = Depends(get_db)):
    """Manually trigger generation of a new change ticket with ML prediction."""
    if app_id:
        app = db.query(Application).filter(Application.app_id == app_id).first()
        if not app:
            raise HTTPException(status_code=404, detail="Application not found")
    else:
        apps = db.query(Application).all()
        if not apps:
            raise HTTPException(status_code=503, detail="No applications seeded yet")
        weights = [a.deployment_frequency for a in apps]
        app = random.choices(apps, weights=weights, k=1)[0]

    ticket = generate_single_change(app, db)
    logger.info("Generated change %s for app %s (risk=%s)", ticket.change_id, app.app_name, ticket.predicted_risk_category)
    return ticket
