import pytest
from app.core.config import settings

# Force mock settings during test execution before importing other modules
settings.OCR_PROVIDER = "mock"
settings.DATABASE_URL = "sqlite:///:memory:"

from app.core.database import engine, SessionLocal as TestingSessionLocal, get_db
from sqlalchemy import event
from fastapi.testclient import TestClient
import app.models

from app.main import app as fastapi_app
from app.models.base import Base

@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()



@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as test_client:
        yield test_client
    fastapi_app.dependency_overrides.clear()
