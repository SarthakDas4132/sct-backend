import uuid
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Uuid, ForeignKey
from sqlalchemy.sql import func
from app.models.base import Base

class CustomerFeedback(Base):
    __tablename__ = "customer_feedbacks"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id"), unique=True, nullable=False)
    customer_id = Column(Uuid, ForeignKey("customers.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1 to 5
    comments = Column(String, nullable=True)
    satisfied = Column(Boolean, nullable=False, default=True)
    recommend = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
