import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.core.database import get_db
from app.models.base import Base
from app.models.user import User
from app.core.security import get_password_hash

# In-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(name="db")
def db_fixture():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        # Seed users for tests
        users = [
            {"username": "junnar_exec", "email": "junnar@test.com", "role": "Branch RTO Executive", "branch": "Junnar", "full_name": "Junnar Exec"},
            {"username": "ambegaon_exec", "email": "ambegaon@test.com", "role": "Branch RTO Executive", "branch": "Ambegaon", "full_name": "Ambegaon Exec"},
            {"username": "rto_manager", "email": "manager@test.com", "role": "Main Branch RTO Manager", "branch": None, "full_name": "RTO Manager"},
            {"username": "super_admin", "email": "admin@test.com", "role": "Super Admin", "branch": None, "full_name": "Super Admin"},
        ]
        for u in users:
            db_user = User(
                username=u["username"],
                email=u["email"],
                role=u["role"],
                branch=u["branch"],
                full_name=u["full_name"],
                hashed_password=get_password_hash("password123"),
                is_active=True
            )
            db.add(db_user)
        db.commit()
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(name="client")
def client_fixture(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
