import uuid
import random
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Uuid, ForeignKey, Integer, Float, event
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

def generate_job_card_number():
    now = datetime.now()
    year = now.strftime("%Y")
    month = now.strftime("%m")
    day = now.strftime("%d")
    rand = random.randint(1000, 9999)
    return f"JC-{year}{month}{day}-{rand}"

class JobCard(Base):
    __tablename__ = "job_cards"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    job_card_number = Column(String, unique=True, nullable=False, default=generate_job_card_number, index=True)
    service_request_id = Column(Uuid, ForeignKey("service_requests.id"), nullable=False)
    customer_id = Column(Uuid, ForeignKey("customers.id"), nullable=False)
    mechanic_id = Column(Uuid, ForeignKey("mechanics.id"), nullable=False)
    branch_id = Column(Uuid, ForeignKey("branches.id"), nullable=False)
    tractor_id = Column(Uuid, ForeignKey("tractors.id"), nullable=False)
    complaint = Column(String, nullable=False)
    additional_complaint_notes = Column(String, nullable=True)
    priority = Column(String, nullable=False)
    status = Column(String, nullable=False, default="Assigned") 
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    actual_service_duration = Column(Float, nullable=True)
    mechanic_notes = Column(String, nullable=True)
    work_summary = Column(String, nullable=True)

    # Inspection details (filled post inspection)
    observed_problem = Column(String, nullable=True)
    diagnosis = Column(String, nullable=True)
    estimated_repair_time = Column(Integer, nullable=True) # in hours
    service_type = Column(String, nullable=True) # On Site, Workshop
    inspection_notes = Column(String, nullable=True)

    # Completion details
    work_performed = Column(String, nullable=True)
    mechanic_remarks = Column(String, nullable=True)
    service_summary = Column(String, nullable=True)

    # Relationships
    service_request = relationship("ServiceRequest")
    customer = relationship("Customer")
    mechanic = relationship("Mechanic")
    branch = relationship("Branch")
    tractor = relationship("Tractor")

    parts = relationship("JobCardPart", back_populates="job_card", cascade="all, delete-orphan")
    timeline = relationship("JobCardTimeline", back_populates="job_card", cascade="all, delete-orphan", order_by="JobCardTimeline.timestamp")
    attachments = relationship("JobCardAttachment", back_populates="job_card", cascade="all, delete-orphan")

# Register event listener to automatically insert "Assigned" event to timeline on creation
@event.listens_for(JobCard, "after_insert")
def after_job_card_insert(mapper, connection, target):
    from app.models.job_card_timeline import JobCardTimeline
    now = datetime.utcnow()
    event_id = uuid.uuid4()
    connection.execute(
        JobCardTimeline.__table__.insert().values(
            id=event_id,
            job_card_id=target.id,
            event_name="Assigned",
            timestamp=now,
            notes="Job Card generated and assigned automatically."
        )
    )
