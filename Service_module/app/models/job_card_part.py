import uuid
from sqlalchemy import Column, String, Integer, DateTime, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class JobCardPart(Base):
    __tablename__ = "job_card_parts"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id"), nullable=False)
    item = Column(String, nullable=False)
    quantity_required = Column(Integer, nullable=False, default=1)
    remarks = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_card = relationship("JobCard", back_populates="parts")
