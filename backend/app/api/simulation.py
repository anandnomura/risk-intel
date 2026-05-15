import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.schemas import SimulationStatus
from app.jobs import scheduler as sched

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/start", response_model=SimulationStatus)
def start_simulation():
    sched.resume_simulation()
    logger.info("Simulation started via API.")
    return SimulationStatus(running=True, message="Simulation engine running — generating changes and incidents.")


@router.post("/stop", response_model=SimulationStatus)
def stop_simulation():
    sched.pause_simulation()
    logger.info("Simulation paused via API.")
    return SimulationStatus(running=False, message="Simulation engine paused.")


@router.post("/reset")
def reset_simulation(db: Session = Depends(get_db)):
    """Delete all generated data and re-seed from scratch."""
    from app.models.models import ChangeTicket, Incident, PredictionOutcome, ModelTrainingHistory
    logger.warning("Simulation RESET requested — purging all data.")
    db.query(PredictionOutcome).delete()
    db.query(Incident).delete()
    db.query(ChangeTicket).delete()
    db.query(ModelTrainingHistory).delete()
    db.commit()

    from app.db.init_db import initialize_database
    import asyncio
    asyncio.create_task(initialize_database())

    return {"message": "Reset initiated. Data will be re-seeded automatically."}


@router.get("/status", response_model=SimulationStatus)
def simulation_status():
    running = sched.is_simulation_running()
    return SimulationStatus(
        running=running,
        message="Simulation running" if running else "Simulation paused",
    )
