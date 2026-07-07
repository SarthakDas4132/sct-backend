from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict, model_validator
from app.schemas.item import ItemMasterResponse


class ProcurementItemInput(BaseModel):
    """
    A single item in the procurement payload.

    item_name is matched against ItemMaster.name (exact match for MVP).
    If no match is found, a new ItemMaster entry is created immediately
    without admin approval.

    This schema is shared by both:
    - Manual entry (POST /procurements/manual)
    - OCR confirmation (POST /procurements/ocr/confirm)

    The ProcurementService never knows which input method was used.
    """
    item_name: str = Field(..., description="Name of the item — matched against Item Master by exact name")
    quantity_received: int = Field(..., gt=0, description="Quantity received (positive whole number)")
    notes: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def populate_quantity_received(cls, data):
        if isinstance(data, dict):
            if "quantity" in data and "quantity_received" not in data:
                data["quantity_received"] = data["quantity"]
        return data


class ProcurementInput(BaseModel):
    """
    Shared procurement payload. Used identically by manual entry and OCR confirmation.
    """
    notes: Optional[str] = None
    items: List[ProcurementItemInput] = Field(
        ..., min_length=1, description="One or more items received in this procurement"
    )

class ProcurementConfirmInput(BaseModel):
    """
    Input schema for OCR confirmation. If items are omitted,
    the backend automatically resolves them from the cached extraction.
    """
    notes: Optional[str] = None
    items: Optional[List[ProcurementItemInput]] = None

class ProcurementItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    procurement_id: int
    item_master_id: int
    quantity_received: int
    line_number: int
    notes: Optional[str] = None
    item_master: Optional[ItemMasterResponse] = None


class ProcurementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    notes: Optional[str] = None
    status: str = "PDI_IN_PROGRESS"
    created_at: datetime
    updated_at: datetime
    items: List[ProcurementItemResponse] = []
