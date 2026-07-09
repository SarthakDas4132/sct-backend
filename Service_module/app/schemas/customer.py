from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class CustomerBase(BaseModel):
    name: str
    phone: str
    village: str
    taluka: str
    district: str
    latitude: float
    longitude: float
    preferred_service_location: str

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
