from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class BarcodeGenerateInput(BaseModel):
    procurement_id: int = Field(..., description="The ID of the procurement to generate barcodes for")


class BarcodeDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    barcode: str
    procurement_item_id: int
    status: str
    created_at: datetime
    updated_at: datetime
