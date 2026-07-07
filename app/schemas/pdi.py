from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.item import ItemMasterResponse


class BarcodeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    barcode: str
    status: str
    created_at: datetime
    updated_at: datetime


class VerificationSummaryResponse(BaseModel):
    expected: int = Field(..., description="Total count of expected items / barcodes")
    verified: int = Field(..., description="Count of barcodes successfully verified")
    pending: int = Field(..., description="Count of barcodes still pending verification")


class ProcurementItemPDIResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    line_number: int
    quantity_received: int
    item_master: Optional[ItemMasterResponse] = None
    barcodes: List[BarcodeResponse] = []


class ProcurementPDIResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[ProcurementItemPDIResponse] = []
    progress: Optional[VerificationSummaryResponse] = None


class BarcodeScanInput(BaseModel):
    barcode: str = Field(..., min_length=1, description="The unique barcode string to scan")
    status: str = Field("Verified", description="The status of the barcode scan: Verified, Missing, or Damaged")
