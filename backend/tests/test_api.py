import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.database import Base, get_db

# In-memory test database
TEST_DB_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    from app.models import models  # noqa
    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_list_apps_empty(client):
    response = client.get("/api/apps")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_changes_empty(client):
    response = client.get("/api/changes")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_list_incidents_empty(client):
    response = client.get("/api/incidents")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_dashboard_executive(client):
    response = client.get("/api/dashboard/executive")
    assert response.status_code == 200
    data = response.json()
    assert "total_releases" in data
    assert "change_success_rate" in data
    assert "model_accuracy" in data


def test_dashboard_correlation(client):
    response = client.get("/api/dashboard/correlation")
    assert response.status_code == 200
    data = response.json()
    assert "total_predictions" in data
    assert "accuracy" in data


def test_dashboard_heatmap(client):
    response = client.get("/api/dashboard/heatmap")
    assert response.status_code == 200
    data = response.json()
    assert "apps" in data


def test_simulation_status(client):
    response = client.get("/api/simulation/status")
    assert response.status_code == 200
    data = response.json()
    assert "running" in data


def test_app_not_found(client):
    response = client.get("/api/apps/nonexistent-id")
    assert response.status_code == 404


def test_change_not_found(client):
    response = client.get("/api/changes/CHGNOTEXIST")
    assert response.status_code == 404


def test_prediction_not_found(client):
    response = client.get("/api/predictions/CHGNOTEXIST")
    assert response.status_code == 404
