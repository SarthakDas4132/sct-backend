import uuid
from sqlalchemy import Column, String, DateTime, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

class JobCardAttachment(Base):
    __tablename__ = "job_card_attachments"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id"), nullable=False)
    file_path = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    attachment_type = Column(String, nullable=False) # Before Image, After Image, Video, Document
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_card = relationship("JobCard", back_populates="attachments")
