import uuid
from sqlalchemy import Column, String, DateTime, Uuid, ForeignKey
from sqlalchemy.sql import func
from app.models.base import Base

class JobMedia(Base):
    __tablename__ = "job_media"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id", ondelete="CASCADE"), nullable=False)
    media_type = Column(String, nullable=False)  # Before Image, After Image, Video, Document
    file_path = Column(String, nullable=False)
    uploaded_by = Column(String, nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
