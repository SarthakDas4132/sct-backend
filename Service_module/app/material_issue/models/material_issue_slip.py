import uuid
import random
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Uuid, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.models.base import Base

def generate_slip_number():
    now = datetime.now()
    year = now.strftime("%Y")
    month = now.strftime("%m")
    day = now.strftime("%d")
    rand = random.randint(1000, 9999)
    return f"MIS-{year}{month}{day}-{rand}"

class MaterialIssueSlip(Base):
    __tablename__ = "material_issue_slips"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    slip_number = Column(String, unique=True, nullable=False, default=generate_slip_number, index=True)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id"), nullable=False)
    mechanic_id = Column(Uuid, ForeignKey("mechanics.id"), nullable=False)
    branch_id = Column(Uuid, ForeignKey("branches.id"), nullable=False)
    status = Column(String, nullable=False, default="Draft") # Draft, Requested, Approved, Issued, Collected, Cancelled
    total_items = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    job_card = relationship("JobCard", backref="material_slips")
    mechanic = relationship("Mechanic", backref="material_slips")
    branch = relationship("Branch", backref="material_slips")
    items = relationship("MaterialIssueItem", back_populates="slip", cascade="all, delete-orphan")
