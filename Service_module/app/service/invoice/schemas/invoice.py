from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional
from datetime import datetime

class InvoiceCreate(BaseModel):
    job_card_id: UUID
    inspection_charges: float = Field(default=0.0, ge=0.0)
    repair_charges: float = Field(default=0.0, ge=0.0)
    visiting_charges: float = Field(default=0.0, ge=0.0)
    other_charges: float = Field(default=0.0, ge=0.0)
    discount_amount: float = Field(default=0.0, ge=0.0)

class PaymentRecord(BaseModel):
    invoice_id: UUID
    payment_amount: float = Field(..., gt=0.0)
    payment_mode: str = Field(..., description="Cash, UPI, Card, Cheque, Bank Transfer")

class InvoiceResponse(BaseModel):
    id: UUID
    invoice_number: str
    job_card_id: UUID
    customer_id: UUID
    mechanic_id: UUID
    branch_id: UUID
    service_date: datetime
    parts_total: float
    labour_total: float
    inspection_charges: float
    repair_charges: float
    visiting_charges: float
    other_charges: float
    gst_amount: float
    discount_amount: float
    grand_total: float
    payment_status: str
    payment_mode: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
