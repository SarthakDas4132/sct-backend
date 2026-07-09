import uuid
from pydantic import BaseModel, ConfigDict
from typing import Optional

class SparePartBase(BaseModel):
    name: str
    category: str
    available_quantity: float
    unit: str
    description: Optional[str] = None

class SparePartCreate(SparePartBase):
    pass

class SparePart(SparePartBase):
    id: uuid.UUID
    
    model_config = ConfigDict(from_attributes=True)
