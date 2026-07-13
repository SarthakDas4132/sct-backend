import uuid
from sqlalchemy import Column, String, Float, DateTime, Uuid, ForeignKey, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class Mechanic(Base):
    __tablename__ = "mechanics"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    employee_code = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    phone_number = Column(String, nullable=False)
    branch_id = Column(Uuid, ForeignKey("branches.id"), nullable=False)
    experience = Column(Integer, nullable=False) # Experience in years
    current_status = Column(String, nullable=False, default="Available") # Available, Busy, Working, On Route, Offline, Leave
    current_latitude = Column(Float, nullable=False)
    current_longitude = Column(Float, nullable=False)
    current_active_jobs = Column(Integer, nullable=False, default=0)
    maximum_jobs_per_day = Column(Integer, nullable=False, default=3)
    skills = Column(String, nullable=False) # Comma-separated: "General Service, Engine"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    branch = relationship("Branch")
