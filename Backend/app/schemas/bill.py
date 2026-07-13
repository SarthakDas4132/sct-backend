from datetime import date, datetime
from decimal import Decimal

from pydantic import Field, field_validator, model_validator

from app.schemas.common import MoneyModel, ORMBaseModel


PAYMENT_METHODS = {
    "Cash",
    "Loan",
    "Loan / Finance",
    "Loan / Finance Payment",
    "UPI",
    "Card",
    "Bank Transfer",
    "Advance",
    "Advance Payment",
}
PAYMENT_STATUSES = {"Pending", "Partially Paid", "Paid", "Financed", "Cancelled"}


class FinanceCompanyCreate(ORMBaseModel):
    name: str = Field(min_length=1, max_length=255)
    contact_person: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=255)

    @field_validator("name", "contact_person", "phone", "email", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class FinanceCompanyRead(ORMBaseModel):
    id: int
    name: str
    contact_person: str | None
    phone: str | None
    email: str | None
    is_active: bool
    created_at: datetime


class BillEMIDetailCreate(MoneyModel):
    tenure_months: int = Field(gt=0)
    emi_amount: Decimal = Field(ge=0)
    first_emi_date: date | None = None
    last_emi_date: date | None = None
    remarks: str | None = Field(default=None, max_length=5000)

    @field_validator("remarks", mode="before")
    @classmethod
    def strip_remarks(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class BillEMIDetailRead(ORMBaseModel):
    id: int
    tenure_months: int
    emi_amount: Decimal
    first_emi_date: date | None
    last_emi_date: date | None
    remarks: str | None


class BillItemUnitCreate(ORMBaseModel):
    serial_number: str | None = Field(default=None, max_length=100)
    engine_number: str | None = Field(default=None, max_length=100)
    chassis_number: str | None = Field(default=None, max_length=100)

    @field_validator("serial_number", "engine_number", "chassis_number", mode="before")
    @classmethod
    def strip_unit_values(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        stripped = value.strip()
        return stripped or None


class BillItemCreate(ORMBaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    unit_details: list[BillItemUnitCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_unit_details(self) -> "BillItemCreate":
        if len(self.unit_details) > self.quantity:
            raise ValueError("Unit detail count cannot exceed quantity.")
        return self


class BillItemRead(ORMBaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    rate: Decimal
    amount: Decimal


class BillPaymentDetails(MoneyModel):
    payment_method: str = Field(default="Cash", max_length=50)
    payment_status: str | None = Field(default=None, max_length=30)
    finance_company_id: int | None = Field(default=None, gt=0)
    payment_reference: str | None = Field(default=None, max_length=128)
    finance_reference: str | None = Field(default=None, max_length=128)
    advance_payment: Decimal = Field(default=Decimal("0.00"), ge=0)
    down_payment: Decimal = Field(default=Decimal("0.00"), ge=0)
    loan_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    paid_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    payment_notes: str | None = Field(default=None, max_length=5000)
    emi_detail: BillEMIDetailCreate | None = None

    @field_validator(
        "payment_method",
        "payment_status",
        "payment_reference",
        "finance_reference",
        "payment_notes",
        mode="before",
    )
    @classmethod
    def normalize_strings(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        stripped = value.strip()
        return stripped or None

    @model_validator(mode="after")
    def validate_payment_details(self) -> "BillPaymentDetails":
        if self.payment_method not in PAYMENT_METHODS:
            raise ValueError("Invalid payment method.")
        if self.payment_status is not None and self.payment_status not in PAYMENT_STATUSES:
            raise ValueError("Invalid payment status.")
        if self.payment_method == "Loan":
            if self.finance_company_id is None:
                raise ValueError("Finance company is required for loan payments.")
            if self.loan_amount <= 0:
                raise ValueError("Loan amount must be greater than zero for loan payments.")
            if self.emi_detail is None:
                raise ValueError("EMI details are required for loan payments.")
        elif self.emi_detail is not None:
            raise ValueError("EMI details are only allowed for loan payments.")
        return self


class BillCreate(BillPaymentDetails):
    customer_id: int = Field(gt=0)
    customer_name: str | None = Field(default=None, max_length=255)
    items: list[BillItemCreate] = Field(min_length=1)

    @field_validator("customer_name", mode="before")
    @classmethod
    def strip_customer_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class QuotationBillItemMetadata(ORMBaseModel):
    product_id: int = Field(gt=0)
    unit_details: list[BillItemUnitCreate] = Field(default_factory=list)


class QuotationConvertRequest(BillPaymentDetails):
    item_metadata: list[QuotationBillItemMetadata] = Field(default_factory=list)


class BillRead(ORMBaseModel):
    id: int
    bill_number: str
    customer_id: int | None
    customer_name: str | None
    finance_company_id: int | None
    finance_company_name: str | None
    total_amount: Decimal
    payment_method: str
    payment_status: str
    payment_reference: str | None
    finance_reference: str | None
    advance_payment: Decimal
    down_payment: Decimal
    loan_amount: Decimal
    paid_amount: Decimal
    balance_amount: Decimal
    payment_notes: str | None
    created_at: datetime
    items: list[BillItemRead]
    emi_detail: BillEMIDetailRead | None = None


class BillListRead(ORMBaseModel):
    id: int
    bill_number: str
    customer_id: int | None
    customer_name: str | None
    total_amount: Decimal
    payment_method: str
    payment_status: str
    balance_amount: Decimal
    created_at: datetime


class BillCreateResponse(ORMBaseModel):
    message: str
    bill: BillRead
