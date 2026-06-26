from datetime import datetime
from decimal import Decimal

from pydantic import EmailStr, Field, field_validator

from app.schemas.common import ORMBaseModel


class CustomerBase(ORMBaseModel):
    name: str = Field(min_length=1, max_length=255)
    mobile: str = Field(min_length=5, max_length=20)
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    pincode: str | None = Field(default=None, max_length=20)

    @field_validator("name", "mobile", "address", "city", "state", "pincode", mode="before")
    @classmethod
    def strip_strings(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(ORMBaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    mobile: str | None = Field(default=None, min_length=5, max_length=20)
    email: EmailStr | None = None
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    pincode: str | None = Field(default=None, max_length=20)

    @field_validator("name", "mobile", "address", "city", "state", "pincode", mode="before")
    @classmethod
    def strip_strings(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class CustomerRead(CustomerBase):
    id: int
    customer_code: str
    created_at: datetime


class CustomerQRRead(ORMBaseModel):
    id: int
    customer_id: int
    qr_code: str
    qr_image: str
    created_at: datetime


class CustomerQRScanRequest(ORMBaseModel):
    qr_value: str = Field(min_length=1, max_length=1000)


class PurchasedProductRead(ORMBaseModel):
    bill_id: int
    bill_number: str
    product_id: int
    product_name: str
    quantity: int
    rate: Decimal
    amount: Decimal
    purchase_date: datetime


class CustomerProfileRead(ORMBaseModel):
    customer: CustomerRead
    purchased_products: list[PurchasedProductRead]
    bill_history: list["BillRead"]
    warranties: list["WarrantyRead"]
    service_history: list["ServiceRecordRead"]
    qr: CustomerQRRead | None = None


from app.schemas.bill import BillRead  # noqa: E402
from app.schemas.service_record import ServiceRecordRead  # noqa: E402
from app.schemas.warranty import WarrantyRead  # noqa: E402

CustomerProfileRead.model_rebuild()
