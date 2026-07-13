from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class BranchBase(BaseModel):
    name: str
    taluka: str
    district: str
    latitude: float
    longitude: float

class BranchCreate(BranchBase):
    pass

class Branch(BranchBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
