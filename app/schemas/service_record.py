from datetime import date, datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.schemas.common import ORMBaseModel


class ServiceScheduleRead(ORMBaseModel):
    id: int
    customer_id: int
    product_id: int
    customer_product_id: int
    warranty_id: int | None
    schedule_label: str
    service_type: str
    sequence_number: int
    due_km: int
    status: str
    created_at: datetime
    completed_at: datetime | None


class ServiceRecordCreate(ORMBaseModel):
    customer_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    customer_product_id: int | None = Field(default=None, gt=0)
    warranty_id: int | None = Field(default=None, gt=0)
    warranty_claim_id: int | None = Field(default=None, gt=0)
    schedule_id: int | None = Field(default=None, gt=0)
    service_type: str = Field(default="Paid Service", max_length=30)
    service_date: date
    current_km: int | None = Field(default=None, ge=0)
    due_km: int | None = Field(default=None, ge=0)
    issue_description: str | None = Field(default=None, max_length=5000)
    remarks: str | None = Field(default=None, max_length=5000)
    spare_parts_used: str | None = Field(default=None, max_length=5000)
    technician_name: str | None = Field(default=None, max_length=255)
    service_charge: Decimal = Field(default=Decimal("0.00"), ge=0)
    status: str = Field(default="Completed", max_length=20)

    @field_validator(
        "service_type",
        "issue_description",
        "remarks",
        "spare_parts_used",
        "technician_name",
        "status",
        mode="before",
    )
    @classmethod
    def strip_text(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        stripped = value.strip()
        return stripped or None


class ServiceRecordRead(ORMBaseModel):
    id: int
    customer_id: int
    product_id: int
    customer_product_id: int | None
    warranty_id: int | None
    warranty_claim_id: int | None
    schedule_id: int | None
    job_card_number: str | None
    service_type: str
    service_date: date
    current_km: int | None
    due_km: int | None
    issue_description: str | None
    remarks: str | None
    spare_parts_used: str | None
    technician_name: str | None
    service_charge: Decimal
    status: str
    created_at: datetime
    completed_at: datetime | None
    schedule: ServiceScheduleRead | None = None
