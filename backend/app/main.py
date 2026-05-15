import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging_config import setup_logging
from app.db.init_db import initialize_database
from app.jobs.scheduler import start_scheduler, stop_scheduler
from app.api import apps, changes, incidents, predictions, shap_routes, dashboard, simulation

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info("  Release Risk Intelligence Platform  v%s", settings.VERSION)
    logger.info("=" * 60)
    await initialize_database()
    start_scheduler()
    yield
    stop_scheduler()
    logger.info("Platform shut down.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description=(
        "AI-Driven Release Risk Intelligence Platform — predictive risk scoring, "
        "SHAP explainability, CAB augmentation, and RCA correlation."
    ),
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(apps.router, prefix="/api/apps", tags=["Applications"])
app.include_router(changes.router, prefix="/api/changes", tags=["Changes"])
app.include_router(incidents.router, prefix="/api/incidents", tags=["Incidents"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
app.include_router(shap_routes.router, prefix="/api/shap", tags=["SHAP Explainability"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(simulation.router, prefix="/api/simulation", tags=["Simulation"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "version": settings.VERSION, "service": settings.APP_NAME}
