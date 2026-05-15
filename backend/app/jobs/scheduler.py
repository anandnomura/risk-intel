import logging
import random
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings

logger = logging.getLogger(__name__)

_scheduler = BackgroundScheduler(timezone="UTC")
_simulation_paused = False


def _simulation_tick():
    """Generate a new change + possibly an incident every tick."""
    if _simulation_paused:
        return
    from app.db.database import SessionLocal
    from app.models.models import Application
    from app.simulation.change_generator import generate_single_change
    from app.simulation.incident_generator import maybe_generate_incident_for_change

    db = SessionLocal()
    try:
        apps = db.query(Application).all()
        if not apps:
            return
        weights = [a.deployment_frequency for a in apps]
        app = random.choices(apps, weights=weights, k=1)[0]

        change = generate_single_change(app, db)
        logger.info(
            "[SIM] Change %s generated — app=%s risk=%s prob=%.2f",
            change.change_id, app.app_name,
            change.predicted_risk_category, change.predicted_incident_probability or 0,
        )

        incident = maybe_generate_incident_for_change(change, app, db)
        if incident:
            logger.info(
                "[SIM] Incident %s generated — change=%s rca=%s sev=%s mttr=%dmin",
                incident.incident_id, change.change_id,
                incident.root_cause_category, incident.severity, incident.mttr_minutes,
            )

            # Record prediction outcome
            from app.models.models import PredictionOutcome
            import uuid
            import json
            outcome = PredictionOutcome(
                prediction_id=str(uuid.uuid4()),
                change_id=change.change_id,
                predicted_category=change.predicted_rca_category,
                actual_rca_category=incident.root_cause_category,
                prediction_correct=(change.predicted_rca_category == incident.root_cause_category),
                false_positive=False,
                false_negative=(change.predicted_rca_category == "NO_INCIDENT"),
                shap_summary=json.dumps({"model": "live_sim"}),
                model_version="live",
                created_at=datetime.utcnow(),
            )
            db.add(outcome)
            db.commit()
    except Exception as e:
        logger.error("[SIM] Tick error: %s", e, exc_info=True)
    finally:
        db.close()


def _retrain_tick():
    """Periodic model retraining."""
    logger.info("[RETRAIN] Scheduled retraining triggered.")
    from app.db.database import SessionLocal
    from app.ml.training import retrain_model
    from app.explainability.shap_service import invalidate_explainer_cache

    db = SessionLocal()
    try:
        retrain_model(db)
        invalidate_explainer_cache()
    except Exception as e:
        logger.error("[RETRAIN] Error: %s", e, exc_info=True)
    finally:
        db.close()


def start_scheduler():
    _scheduler.add_job(
        _simulation_tick,
        trigger=IntervalTrigger(seconds=settings.SIMULATION_INTERVAL_SECONDS),
        id="simulation_tick",
        replace_existing=True,
    )
    _scheduler.add_job(
        _retrain_tick,
        trigger=IntervalTrigger(minutes=settings.RETRAINING_INTERVAL_MINUTES),
        id="retrain_tick",
        replace_existing=True,
    )
    _scheduler.start()
    logger.info("Scheduler started — simulation every %ds, retraining every %dmin.",
                settings.SIMULATION_INTERVAL_SECONDS, settings.RETRAINING_INTERVAL_MINUTES)


def stop_scheduler():
    if _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped.")


def pause_simulation():
    global _simulation_paused
    _simulation_paused = True


def resume_simulation():
    global _simulation_paused
    _simulation_paused = False


def is_simulation_running() -> bool:
    return _scheduler.running and not _simulation_paused
