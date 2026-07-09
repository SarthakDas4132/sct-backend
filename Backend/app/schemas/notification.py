from datetime import datetime
from typing import Literal

from pydantic import Field

from app.schemas.common import ORMBaseModel


NotificationType = Literal["Email", "SMS", "WhatsApp", "Push"]
NotificationStatus = Literal["Pending", "Sent", "Failed", "Read"]
NotificationTrigger = Literal[
    "Warranty Expiry",
    "Upcoming Service",
    "Low Stock",
    "Reservation Expiry",
    "Payment Reminder",
    "Quotation Approved",
    "Billing Completed",
    "Inventory Transfer",
    "New Customer Registration",
]


from pydantic import Field


class NotificationBase(ORMBaseModel):
    customer_id: int | None = Field(default=None, gt=0)
    title: str = Field(min_length=1, max_length=255)
    message: str = Field(min_length=1, max_length=5000)
    notification_type: NotificationType = "Push"
    module_name: str | None = Field(default=None, max_length=100)
    status: NotificationStatus = "Pending"


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(ORMBaseModel):
    customer_id: int | None = Field(default=None, gt=0)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    message: str | None = Field(default=None, min_length=1, max_length=5000)
    notification_type: NotificationType | None = None
    module_name: str | None = Field(default=None, max_length=100)
    status: NotificationStatus | None = None
    read_at: datetime | None = None


class NotificationResponse(NotificationBase):
    id: int
    created_at: datetime
    read_at: datetime | None = None


class NotificationListResponse(NotificationResponse):
    pass


# Backward compatibility
class NotificationRead(NotificationResponse):
    pass


class NotificationTemplateCreate(ORMBaseModel):
    template_name: str = Field(min_length=1, max_length=150)
    subject: str | None = Field(default=None, max_length=255)
    message_template: str = Field(min_length=1, max_length=5000)
    notification_type: NotificationType = "Push"
    is_active: bool = True


class NotificationTemplateUpdate(ORMBaseModel):
    template_name: str | None = Field(default=None, min_length=1, max_length=150)
    subject: str | None = Field(default=None, max_length=255)
    message_template: str | None = Field(default=None, min_length=1, max_length=5000)
    notification_type: NotificationType | None = None
    is_active: bool | None = None


class NotificationTemplateRead(ORMBaseModel):
    id: int
    template_name: str
    subject: str | None
    message_template: str
    notification_type: str
    is_active: bool


class NotificationHistoryRead(ORMBaseModel):
    id: int
    notification_id: int
    sent_at: datetime
    delivery_status: str
    remarks: str | None


class NotificationSendRequest(ORMBaseModel):
    remarks: str | None = Field(default=None, max_length=1000)


class NotificationTriggerRequest(ORMBaseModel):
    trigger_name: NotificationTrigger
    customer_id: int | None = Field(default=None, gt=0)
    notification_type: NotificationType = "Push"
    days: int = Field(default=30, ge=1, le=365)


class NotificationTriggerResponse(ORMBaseModel):
    trigger_name: str
    created_count: int
    notifications: list[NotificationRead]
