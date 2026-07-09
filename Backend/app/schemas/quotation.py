from datetime import datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.schemas.bill import BillRead
from app.schemas.common import ORMBaseModel


class QuotationItemBase(ORMBaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class QuotationItemCreate(QuotationItemBase):
    pass


class QuotationItemUpdate(ORMBaseModel):
    product_id: int | None = Field(default=None, gt=0)
    quantity: int | None = Field(default=None, gt=0)


class QuotationBase(ORMBaseModel):
    customer_id: int = Field(gt=0)
    model_name: str = Field(min_length=1, max_length=255)
    invoice_value: Decimal = Field(gt=0)
    insurance: Decimal = Field(ge=0)
    rto: Decimal = Field(ge=0)
    tcs: Decimal = Field(ge=0)
    fast_tag: Decimal = Field(ge=0)
    extended_warranty: Decimal = Field(ge=0)
    accessories: Decimal = Field(ge=0)
    vas: Decimal = Field(ge=0)
    customer_advisor: str = Field(min_length=1, max_length=255)
    advisor_mobile: str = Field(min_length=1, max_length=20)
    notes: str | None = Field(default=None, max_length=5000)

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_notes(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        stripped = value.strip()
        return stripped or None


class QuotationCreate(QuotationBase):
    items: list[QuotationItemCreate] = Field(min_length=1)


class QuotationUpdate(ORMBaseModel):
    customer_id: int | None = Field(default=None, gt=0)
    model_name: str | None = Field(default=None, min_length=1, max_length=255)
    invoice_value: Decimal | None = Field(default=None, gt=0)
    insurance: Decimal | None = Field(default=None, ge=0)
    rto: Decimal | None = Field(default=None, ge=0)
    tcs: Decimal | None = Field(default=None, ge=0)
    fast_tag: Decimal | None = Field(default=None, ge=0)
    extended_warranty: Decimal | None = Field(default=None, ge=0)
    accessories: Decimal | None = Field(default=None, ge=0)
    vas: Decimal | None = Field(default=None, ge=0)
    customer_advisor: str | None = Field(default=None, min_length=1, max_length=255)
    advisor_mobile: str | None = Field(default=None, min_length=1, max_length=20)
    notes: str | None = Field(default=None, max_length=5000)
    items: list[QuotationItemCreate] | None = Field(default=None, min_length=1)

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_notes(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        stripped = value.strip()
        return stripped or None


class QuotationRejectRequest(ORMBaseModel):
    reason: str = Field(min_length=1, max_length=5000)

    @field_validator("reason")
    @classmethod
    def normalize_reason(cls, value: str) -> str:
        return value.strip()


class QuotationItemRead(ORMBaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    rate: Decimal
    amount: Decimal


class QuotationRead(ORMBaseModel):
    id: int
    quotation_number: str
    customer_id: int
    converted_bill_id: int | None
    customer_name: str
    customer_mobile: str
    customer_address: str | None
    model_name: str | None
    invoice_value: Decimal
    insurance: Decimal
    rto: Decimal
    tcs: Decimal
    fast_tag: Decimal
    extended_warranty: Decimal
    accessories: Decimal
    vas: Decimal
    customer_advisor: str | None
    advisor_mobile: str | None
    status: str
    notes: str | None
    rejection_reason: str | None
    total_amount: Decimal
    approved_at: datetime | None
    rejected_at: datetime | None
    converted_at: datetime | None
    created_at: datetime
    updated_at: datetime
    items: list[QuotationItemRead] = Field(default_factory=list)


class QuotationListRead(ORMBaseModel):
    id: int
    quotation_number: str
    customer_id: int
    converted_bill_id: int | None
    customer_name: str
    customer_mobile: str
    model_name: str | None
    customer_advisor: str | None
    advisor_mobile: str | None
    status: str
    total_amount: Decimal
    created_at: datetime
    updated_at: datetime


class QuotationCreateResponse(ORMBaseModel):
    message: str
    quotation: QuotationRead


class QuotationActionResponse(ORMBaseModel):
    message: str
    quotation: QuotationRead
    bill: BillRead | None = None
