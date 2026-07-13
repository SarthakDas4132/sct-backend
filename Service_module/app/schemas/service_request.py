from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class ServiceRequestBase(BaseModel):
    customer_id: UUID
    tractor_id: UUID
    complaint: str
    priority: str
    preferred_date: date
    customer_latitude: float | None = None
    customer_longitude: float | None = None

class ServiceRequestCreate(ServiceRequestBase):
    pass

class ServiceRequestStatusUpdate(BaseModel):
    status: str

class ServiceRequest(BaseModel):
    id: UUID
    customer_id: UUID
    tractor_id: UUID
    complaint: str
    priority: str
    preferred_date: date
    customer_latitude: float
    customer_longitude: float
    status: str
    assigned_mechanic_id: UUID | None = None
    branch_id: UUID | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
