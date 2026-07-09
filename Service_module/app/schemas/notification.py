from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class NotificationBase(BaseModel):
    mechanic_id: UUID | None = None
    title: str
    message: str
    is_read: bool = False

class NotificationCreate(NotificationBase):
    pass

class Notification(NotificationBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
