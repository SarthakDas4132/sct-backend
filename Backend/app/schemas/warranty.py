from datetime import date, datetime

from pydantic import Field, field_validator

from app.schemas.common import ORMBaseModel
from app.schemas.service_record import ServiceRecordRead


class WarrantyRead(ORMBaseModel):
    id: int
    warranty_number: str | None
    customer_id: int
    product_id: int
    customer_product_id: int | None
    bill_id: int | None
    purchase_date: date
    expiry_date: date
    status: str
    created_at: datetime


class WarrantyDetailRead(WarrantyRead):
    customer_name: str
    product_name: str
    service_records: list[ServiceRecordRead] = Field(default_factory=list)
    claim_history: list["WarrantyClaimRead"] = Field(default_factory=list)
    documents: list["WarrantyDocumentRead"] = Field(default_factory=list)
    customer_product: "CustomerProductRead | None" = None


class WarrantyClaimCreate(ORMBaseModel):
    issue_description: str = Field(min_length=1, max_length=5000)
    remarks: str | None = Field(default=None, max_length=5000)

    @field_validator("issue_description", "remarks", mode="before")
    @classmethod
    def strip_claim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class WarrantyClaimRead(ORMBaseModel):
    id: int
    warranty_id: int
    customer_id: int
    product_id: int
    service_record_id: int | None
    claim_date: date
    issue_description: str
    status: str
    remarks: str | None
    created_at: datetime


class WarrantyClaimStatusUpdate(ORMBaseModel):
    status: str = Field(min_length=1, max_length=20)
    remarks: str | None = Field(default=None, max_length=5000)

    @field_validator("status", mode="before")
    @classmethod
    def normalize_status(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("remarks", mode="before")
    @classmethod
    def strip_remarks(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class WarrantyDocumentRead(ORMBaseModel):
    id: int
    warranty_id: int
    file_path: str
    document_type: str
    uploaded_at: datetime


class WarrantyDocumentUpload(ORMBaseModel):
    document_type: str = Field(min_length=1, max_length=100)

    @field_validator("document_type", mode="before")
    @classmethod
    def strip_document_type(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class CustomerProductRead(ORMBaseModel):
    id: int
    customer_id: int
    product_id: int
    bill_id: int | None
    bill_item_id: int | None
    serial_number: str | None
    engine_number: str | None
    chassis_number: str | None
    purchase_date: date


class CustomerProductCreate(ORMBaseModel):
    customer_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    bill_id: int | None = Field(default=None, gt=0)
    bill_item_id: int | None = Field(default=None, gt=0)
    serial_number: str | None = Field(default=None, max_length=100)
    engine_number: str | None = Field(default=None, max_length=100)
    chassis_number: str | None = Field(default=None, max_length=100)
    purchase_date: date

    @field_validator("serial_number", "engine_number", "chassis_number", mode="before")
    @classmethod
    def strip_tracking_numbers(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class CustomerProductUpdate(ORMBaseModel):
    bill_item_id: int | None = Field(default=None, gt=0)
    serial_number: str | None = Field(default=None, max_length=100)
    engine_number: str | None = Field(default=None, max_length=100)
    chassis_number: str | None = Field(default=None, max_length=100)
    purchase_date: date | None = None

    @field_validator("serial_number", "engine_number", "chassis_number", mode="before")
    @classmethod
    def strip_tracking_numbers(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class WarrantyExpiryAlertRead(ORMBaseModel):
    warranty_id: int
    warranty_number: str | None
    customer_name: str
    product_name: str
    expiry_date: date
    days_remaining: int = Field(description="Negative when the warranty has already expired.")


class WarrantyStatusRead(ORMBaseModel):
    warranty_id: int
    product_id: int
    status: str
    expiry_date: date
    days_remaining: int = Field(description="Negative when warranty has expired.")


WarrantyDetailRead.model_rebuild()
