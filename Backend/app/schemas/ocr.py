from typing import List, Optional
from pydantic import BaseModel, Field


class OCRExtractedItem(BaseModel):
    """
    A single item extracted by the OCR pipeline from an invoice.
    Presented to the user for review and correction before saving.
    """
    item_name: str
    quantity_received: int = Field(default=1, ge=1)
    price: Optional[float] = Field(None, description="Extracted price/rate of the item")


class OCRExtractResponse(BaseModel):
    """
    Response returned after OCR processing.

    The data is NOT saved at this stage. The user must review, optionally correct,
    and then confirm via POST /procurements/ocr/confirm using a ProcurementInput payload.
    """
    raw_text: str = Field(description="Full raw text extracted from the document (for transparency and debugging)")
    items: List[OCRExtractedItem] = Field(description="Structured items parsed from the raw text")
    confidence_note: str = Field(
        default="OCR extraction complete. Please review items carefully before confirming.",
        description="User-facing note about OCR confidence"
    )
    page_count: Optional[int] = None
