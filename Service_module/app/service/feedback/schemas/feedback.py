from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional
from datetime import datetime

class FeedbackCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comments: Optional[str] = None
    satisfied: bool = True
    recommend: bool = True

class FeedbackResponse(BaseModel):
    id: UUID
    job_card_id: UUID
    customer_id: UUID
    rating: int
    comments: Optional[str] = None
    satisfied: bool
    recommend: bool
    created_at: datetime

    class Config:
        from_attributes = True
