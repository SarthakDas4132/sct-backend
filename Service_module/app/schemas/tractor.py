from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class TractorBase(BaseModel):
    customer_id: UUID
    model: str
    registration_number: str
    engine_number: str
    chassis_number: str
    purchase_date: date
    warranty_status: str = "Active" # Active, Expired
    current_hours: int = 0
    last_service_date: date | None = None

class TractorCreate(TractorBase):
    pass

class Tractor(TractorBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
