from datetime import datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.schemas.common import ORMBaseModel


class BillItemCreate(ORMBaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class BillCreate(ORMBaseModel):
    customer_name: str | None = Field(default=None, max_length=255)
    items: list[BillItemCreate] = Field(min_length=1)

    @field_validator("customer_name")
    @classmethod
    def normalize_customer_name(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else value


class BillItemRead(ORMBaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    rate: Decimal
    amount: Decimal


class BillRead(ORMBaseModel):
    id: int
    bill_number: str
    customer_name: str | None
    total_amount: Decimal
    created_at: datetime
    items: list[BillItemRead]


class BillListRead(ORMBaseModel):
    id: int
    bill_number: str
    customer_name: str | None
    total_amount: Decimal
    created_at: datetime


class BillCreateResponse(ORMBaseModel):
    message: str
    bill: BillRead
