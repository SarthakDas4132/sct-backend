from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.notification import (
    NotificationCreate,
    NotificationHistoryRead,
    NotificationResponse,
    NotificationListResponse,
    NotificationSendRequest,
    NotificationTemplateCreate,
    NotificationTemplateRead,
    NotificationTemplateUpdate,
    NotificationTriggerRequest,
    NotificationTriggerResponse,
)
from app.services.notification_service import NotificationService


router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
def create_notification(payload: NotificationCreate, db: Session = Depends(get_db)) -> NotificationResponse:
    return NotificationService.create_notification(db, payload)


@router.post("/{notification_id}/send", response_model=NotificationResponse)
def send_notification(
    notification_id: int,
    payload: NotificationSendRequest | None = None,
    db: Session = Depends(get_db),
) -> NotificationResponse:
    return NotificationService.send_notification(db, notification_id, remarks=payload.remarks if payload else None)


@router.get("", response_model=list[NotificationListResponse])
def get_notifications(db: Session = Depends(get_db)) -> list[NotificationListResponse]:
    return NotificationService.list_notifications(db)


@router.get("/customer/{customer_id}", response_model=list[NotificationListResponse])
def get_notifications_by_customer(customer_id: int, db: Session = Depends(get_db)) -> list[NotificationListResponse]:
    return NotificationService.list_customer_notifications(db, customer_id)


@router.post("/templates", response_model=NotificationTemplateRead, status_code=status.HTTP_201_CREATED)
def create_notification_template(
    payload: NotificationTemplateCreate,
    db: Session = Depends(get_db),
) -> NotificationTemplateRead:
    return NotificationService.create_template(db, payload)


@router.get("/templates", response_model=list[NotificationTemplateRead])
def list_notification_templates(
    include_inactive: bool = True,
    db: Session = Depends(get_db),
) -> list[NotificationTemplateRead]:
    return NotificationService.list_templates(db, include_inactive=include_inactive)


@router.get("/templates/{template_id}", response_model=NotificationTemplateRead)
def get_notification_template(template_id: int, db: Session = Depends(get_db)) -> NotificationTemplateRead:
    return NotificationService.get_template(db, template_id)


@router.patch("/templates/{template_id}", response_model=NotificationTemplateRead)
def update_notification_template(
    template_id: int,
    payload: NotificationTemplateUpdate,
    db: Session = Depends(get_db),
) -> NotificationTemplateRead:
    return NotificationService.update_template(db, template_id, payload)


@router.delete("/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notification_template(template_id: int, db: Session = Depends(get_db)) -> Response:
    NotificationService.delete_template(db, template_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/triggers/run", response_model=NotificationTriggerResponse)
def run_notification_trigger(
    payload: NotificationTriggerRequest,
    db: Session = Depends(get_db),
) -> NotificationTriggerResponse:
    notifications = NotificationService.run_trigger(
        db,
        payload.trigger_name,
        customer_id=payload.customer_id,
        notification_type=payload.notification_type,
        days=payload.days,
    )
    return {
        "trigger_name": payload.trigger_name,
        "created_count": len(notifications),
        "notifications": notifications,
    }


@router.get("/{notification_id}", response_model=NotificationResponse)
def get_notification(notification_id: int, db: Session = Depends(get_db)) -> NotificationResponse:
    return NotificationService.get_notification(db, notification_id)


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_as_read(notification_id: int, db: Session = Depends(get_db)) -> NotificationResponse:
    return NotificationService.mark_as_read(db, notification_id)


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_notification(notification_id: int, db: Session = Depends(get_db)) -> Response:
    NotificationService.delete_notification(db, notification_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{notification_id}/history", response_model=list[NotificationHistoryRead])
def get_notification_history(
    notification_id: int,
    db: Session = Depends(get_db),
) -> list[NotificationHistoryRead]:
    return NotificationService.get_history(db, notification_id)
