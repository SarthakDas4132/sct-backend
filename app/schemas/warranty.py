from datetime import date, datetime

from pydantic import Field

from app.schemas.common import ORMBaseModel


class WarrantyRead(ORMBaseModel):
    id: int
    customer_id: int
    product_id: int
    bill_id: int | None
    purchase_date: date
    expiry_date: date
    status: str
    created_at: datetime


class WarrantyStatusRead(ORMBaseModel):
    warranty_id: int
    product_id: int
    status: str
    expiry_date: date
    days_remaining: int = Field(description="Negative when warranty has expired.")
