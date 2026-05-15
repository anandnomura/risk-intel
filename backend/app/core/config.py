from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "Release Risk Intelligence Platform"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./data/risk_intelligence.db"
    ML_MODEL_PATH: str = "./ml_models"
    SIMULATION_INTERVAL_SECONDS: int = 45
    RETRAINING_INTERVAL_MINUTES: int = 60
    HISTORICAL_CHANGES_COUNT: int = 10000
    HISTORICAL_INCIDENTS_COUNT: int = 2000
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000", "http://frontend:5173"]

    class Config:
        env_file = ".env"


settings = Settings()
