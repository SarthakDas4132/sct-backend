from datetime import datetime
from typing import Any

from app.schemas.common import ORMBaseModel


from pydantic import Field


class AuditLogBase(ORMBaseModel):
    customer_id: int | None = Field(default=None, gt=0)
    module_name: str | None = Field(default=None, max_length=100)
    action: str = Field(min_length=1, max_length=100)
    entity_name: str | None = Field(default=None, max_length=100)
    entity_id: str | None = Field(default=None, max_length=100)
    request_method: str = Field(min_length=1, max_length=10)
    endpoint: str = Field(min_length=1)
    ip_address: str | None = Field(default=None, max_length=64)
    status_code: int | None = Field(default=None, ge=100, le=599)
    old_value: dict[str, Any] | None = None
    new_value: dict[str, Any] | None = None


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogResponse(AuditLogBase):
    id: int
    created_at: datetime


class AuditLogListResponse(AuditLogResponse):
    pass


# Backward compatibility
class AuditLogRead(AuditLogResponse):
    pass
