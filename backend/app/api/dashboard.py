from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.schemas import ExecutiveDashboard, CorrelationDashboard, HeatmapData
from app.services.dashboard_service import (
    get_executive_dashboard,
    get_correlation_dashboard,
    get_heatmap_data,
    get_ml_metrics,
)

router = APIRouter()


@router.get("/executive")
def executive_dashboard(db: Session = Depends(get_db)):
    return get_executive_dashboard(db)


@router.get("/correlation")
def correlation_dashboard(db: Session = Depends(get_db)):
    return get_correlation_dashboard(db)


@router.get("/heatmap")
def heatmap(db: Session = Depends(get_db)):
    return get_heatmap_data(db)


@router.get("/ml-metrics")
def ml_metrics(db: Session = Depends(get_db)):
    return get_ml_metrics(db)
