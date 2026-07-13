from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class JobMediaResponse(BaseModel):
    id: UUID
    job_card_id: UUID
    media_type: str
    file_path: str
    uploaded_by: str
    uploaded_at: datetime

    class Config:
        from_attributes = True
