import uuid
from sqlalchemy import Column, String, Integer, Date, DateTime, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class Tractor(Base):
    __tablename__ = "tractors"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    customer_id = Column(Uuid, ForeignKey("customers.id"), unique=True, nullable=False)
    model = Column(String, nullable=False)
    registration_number = Column(String, unique=True, nullable=False, index=True)
    engine_number = Column(String, unique=True, nullable=False)
    chassis_number = Column(String, unique=True, nullable=False)
    purchase_date = Column(Date, nullable=False)
    warranty_status = Column(String, nullable=False, default="Active") # Active, Expired
    current_hours = Column(Integer, nullable=False, default=0)
    last_service_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer")
