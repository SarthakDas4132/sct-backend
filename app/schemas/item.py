from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ItemMasterCreate(BaseModel):
    """Confirmed minimum fields for creating an Item Master entry."""
    name: str


class ItemMasterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime
    updated_at: datetime
