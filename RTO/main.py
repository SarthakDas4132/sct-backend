import os
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import engine, SessionLocal
from app.core.exceptions import register_exception_handlers
from app.models.base import Base
from app.models.user import User
from app.core.security import get_password_hash
from app.api.routes import router as api_router

# Ensure upload directory exists before mounting
os.makedirs(settings.upload_dir, exist_ok=True)

def create_database_if_not_exists():
    if not settings.database_url.startswith("postgresql"):
        return
    from sqlalchemy import create_engine, text
    db_name = settings.database_url.split("/")[-1]
    postgres_url = settings.database_url.rsplit("/", 1)[0] + "/postgres"
    try:
        temp_engine = create_engine(postgres_url, isolation_level="AUTOCOMMIT")
        with temp_engine.connect() as conn:
            result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname='{db_name}'"))
            if not result.fetchone():
                conn.execute(text(f"CREATE DATABASE {db_name}"))
                print(f"Created database: {db_name}")
        temp_engine.dispose()
    except Exception as e:
        print(f"Database check/creation failed: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Create uploads folder
    os.makedirs(settings.upload_dir, exist_ok=True)
    
    # 1.5 Create database if PostgreSQL
    create_database_if_not_exists()
    
    # 2. Create tables
    Base.metadata.create_all(bind=engine)
    
    # 3. Seed users
    db = SessionLocal()
    try:
        users_to_seed = [
            {"username": "junnar_exec", "email": "junnar@tractoros.com", "role": "Branch RTO Executive", "branch": "Junnar", "full_name": "Junnar Executive"},
            {"username": "ambegaon_exec", "email": "ambegaon@tractoros.com", "role": "Branch RTO Executive", "branch": "Ambegaon", "full_name": "Ambegaon Executive"},
            {"username": "parner_exec", "email": "parner@tractoros.com", "role": "Branch RTO Executive", "branch": "Parner", "full_name": "Parner Executive"},
            {"username": "rto_manager", "email": "manager@tractoros.com", "role": "Main Branch RTO Manager", "branch": None, "full_name": "RTO Manager"},
            {"username": "super_admin", "email": "admin@tractoros.com", "role": "Super Admin", "branch": None, "full_name": "Super Admin"},
        ]
        
        for u_data in users_to_seed:
            existing = db.query(User).filter(User.username == u_data["username"]).first()
            if not existing:
                user = User(
                    username=u_data["username"],
                    email=u_data["email"],
                    role=u_data["role"],
                    branch=u_data["branch"],
                    full_name=u_data["full_name"],
                    hashed_password=get_password_hash("password123"),
                    is_active=True
                )
                db.add(user)
        db.commit()
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()
        
    yield

app = FastAPI(
    title=settings.app_name,
    description="TractorOS RTO Compliance & Centralized Document Management Module",
    version="1.0.0",
    debug=settings.debug,
    lifespan=lifespan
)

# Exception handlers
register_exception_handlers(app)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static file serving for uploads
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

# Include Router
app.include_router(api_router, prefix=settings.api_v1_str)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": settings.app_name,
        "docs_url": "/docs",
        "api_v1_prefix": settings.api_v1_str
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)
