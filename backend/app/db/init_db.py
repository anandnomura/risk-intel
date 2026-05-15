import logging
from app.db.database import engine, Base
from app.models import models  # noqa: F401 — registers all ORM classes

logger = logging.getLogger(__name__)


async def initialize_database() -> None:
    """Create all tables and seed initial data if empty."""
    logger.info("Initialising database schema…")
    Base.metadata.create_all(bind=engine)
    logger.info("Schema ready.")

    from app.db.database import SessionLocal
    from app.models.models import Application

    db = SessionLocal()
    try:
        app_count = db.query(Application).count()
        if app_count == 0:
            logger.info("Empty database detected — running full data seeding pipeline.")
            from app.simulation.app_generator import generate_applications
            from app.simulation.change_generator import generate_historical_changes
            from app.simulation.incident_generator import generate_historical_incidents
            from app.ml.training import train_initial_model

            apps_data = generate_applications()
            for a in apps_data:
                db.add(Application(**a))
            db.commit()
            logger.info("Seeded %d enterprise applications.", len(apps_data))

            apps = db.query(Application).all()
            changes = generate_historical_changes(apps, db)
            logger.info("Seeded %d historical change tickets.", len(changes))

            incidents = generate_historical_incidents(changes, apps, db)
            logger.info("Seeded %d historical incidents.", len(incidents))

            logger.info("Training initial ML model…")
            train_initial_model(db)
            logger.info("Initial model training complete.")
        else:
            logger.info("Database already seeded (%d apps found).", app_count)
            # Ensure a model exists
            from app.ml.training import ensure_model_exists
            ensure_model_exists(db)
    finally:
        db.close()
