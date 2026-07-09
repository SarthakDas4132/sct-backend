import uuid
from sqlalchemy import Column, String, Float, DateTime, Uuid
from sqlalchemy.sql import func
from app.models.base import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    phone = Column(String, nullable=False, index=True)
    village = Column(String, nullable=False)
    taluka = Column(String, nullable=False)
    district = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    preferred_service_location = Column(String, nullable=False) # e.g. "Junnar", "Parner", "Ambegaon"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
