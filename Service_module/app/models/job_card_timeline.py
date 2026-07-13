import uuid
from sqlalchemy import Column, String, DateTime, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class JobCardTimeline(Base):
    __tablename__ = "job_card_timelines"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id"), nullable=False)
    event_name = Column(String, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(String, nullable=True)

    job_card = relationship("JobCard", back_populates="timeline")
