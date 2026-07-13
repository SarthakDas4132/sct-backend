import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional

# --- Cart / Item schemas ---
class MaterialIssueItemBase(BaseModel):
    inventory_item_id: uuid.UUID
    requested_quantity: float = Field(..., gt=0, description="Requested quantity must be greater than zero.")
    remarks: Optional[str] = None

class MaterialIssueItemCreate(MaterialIssueItemBase):
    pass

class MaterialIssueItemUpdate(BaseModel):
    requested_quantity: float = Field(..., gt=0, description="Requested quantity must be greater than zero.")
    remarks: Optional[str] = None

class MaterialIssueItem(BaseModel):
    id: uuid.UUID
    slip_id: uuid.UUID
    inventory_item_id: uuid.UUID
    item_name: str
    requested_quantity: float
    issued_quantity: float
    returned_quantity: float
    consumed_quantity: float
    remarks: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# --- Slip schemas ---
class MaterialIssueSlipBase(BaseModel):
    job_card_id: uuid.UUID
    mechanic_id: uuid.UUID
    branch_id: uuid.UUID

class MaterialIssueSlipCreate(MaterialIssueSlipBase):
    pass

class MaterialIssueSlipUpdate(BaseModel):
    status: Optional[str] = None # Draft, Requested, Approved, Issued, Collected, Cancelled

class MaterialIssueSlip(MaterialIssueSlipBase):
    id: uuid.UUID
    slip_number: str
    status: str
    total_items: int
    created_at: datetime
    updated_at: datetime
    items: List[MaterialIssueItem] = []

    model_config = ConfigDict(from_attributes=True)
