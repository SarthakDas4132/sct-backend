import uuid
from sqlalchemy import Column, String, Float, Date, DateTime, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class ServiceRequest(Base):
    __tablename__ = "service_requests"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    customer_id = Column(Uuid, ForeignKey("customers.id"), nullable=False)
    tractor_id = Column(Uuid, ForeignKey("tractors.id"), nullable=False)
    complaint = Column(String, nullable=False)
    priority = Column(String, nullable=False) # Low, Medium, High, Emergency
    preferred_date = Column(Date, nullable=False)
    customer_latitude = Column(Float, nullable=False)
    customer_longitude = Column(Float, nullable=False)
    status = Column(String, nullable=False, default="New") # New, Assigned, In Progress, Completed, Closed
    assigned_mechanic_id = Column(Uuid, ForeignKey("mechanics.id"), nullable=True)
    branch_id = Column(Uuid, ForeignKey("branches.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer")
    tractor = relationship("Tractor")
    mechanic = relationship("Mechanic")
    branch = relationship("Branch")
