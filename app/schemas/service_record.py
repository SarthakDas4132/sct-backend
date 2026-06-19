from datetime import date, datetime

from pydantic import Field

from app.schemas.common import ORMBaseModel


class ServiceRecordCreate(ORMBaseModel):
    customer_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    service_date: date
    issue_description: str | None = Field(default=None)
    remarks: str | None = Field(default=None)


class ServiceRecordRead(ORMBaseModel):
    id: int
    customer_id: int
    product_id: int
    service_date: date
    issue_description: str | None
    remarks: str | None
    status: str
    created_at: datetime
