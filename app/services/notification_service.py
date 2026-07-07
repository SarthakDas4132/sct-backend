from datetime import date, datetime, timedelta, timezone
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.models.bill import Bill
from app.models.inventory import InventoryReservation
from app.models.notification import Notification, NotificationHistory, NotificationTemplate
from app.models.product import Product
from app.models.service_record import ServiceSchedule
from app.models.warranty import Warranty
from app.schemas.notification import NotificationCreate, NotificationTemplateCreate, NotificationTemplateUpdate


class NotificationProvider(Protocol):
    def send(self, notification: Notification) -> tuple[str, str | None]:
        ...


class LocalNotificationProvider:
    def send(self, notification: Notification) -> tuple[str, str | None]:
        return "Sent", "Recorded locally. External provider integration is not configured."


class NotificationProviderFactory:
    _providers: dict[str, NotificationProvider] = {
        "Email": LocalNotificationProvider(),
        "SMS": LocalNotificationProvider(),
        "WhatsApp": LocalNotificationProvider(),
        "Push": LocalNotificationProvider(),
    }

    @classmethod
    def get_provider(cls, notification_type: str) -> NotificationProvider:
        return cls._providers.get(notification_type, LocalNotificationProvider())


class NotificationService:
    @staticmethod
    def create_notification(db: Session, payload: NotificationCreate) -> Notification:
        notification = Notification(
            customer_id=payload.customer_id,
            title=payload.title,
            message=payload.message,
            notification_type=payload.notification_type,
            module_name=payload.module_name,
            status=payload.status or "Pending",
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def list_notifications(db: Session) -> list[Notification]:
        return list(db.execute(select(Notification).order_by(Notification.created_at.desc())).scalars().all())

    @staticmethod
    def get_notification(db: Session, notification_id: int) -> Notification:
        notification = db.get(Notification, notification_id)
        if notification is None:
            raise NotFoundError("Notification not found.")
        return notification



    @staticmethod
    def list_customer_notifications(db: Session, customer_id: int) -> list[Notification]:
        return list(
            db.execute(
                select(Notification)
                .where(Notification.customer_id == customer_id)
                .order_by(Notification.created_at.desc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def mark_as_read(db: Session, notification_id: int) -> Notification:
        notification = NotificationService.get_notification(db, notification_id)
        notification.status = "Read"
        notification.read_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def delete_notification(db: Session, notification_id: int) -> Notification:
        notification = NotificationService.get_notification(db, notification_id)
        db.delete(notification)
        db.commit()
        return notification

    @staticmethod
    def send_notification(db: Session, notification_id: int, remarks: str | None = None) -> Notification:
        notification = NotificationService.get_notification(db, notification_id)
        provider = NotificationProviderFactory.get_provider(notification.notification_type)
        status, provider_remarks = provider.send(notification)
        notification.status = status if status in {"Pending", "Sent", "Failed", "Read"} else "Failed"
        db.add(
            NotificationHistory(
                notification_id=notification.id,
                delivery_status=notification.status,
                remarks=remarks or provider_remarks,
            )
        )
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def get_history(db: Session, notification_id: int) -> list[NotificationHistory]:
        NotificationService.get_notification(db, notification_id)
        return list(
            db.execute(
                select(NotificationHistory)
                .where(NotificationHistory.notification_id == notification_id)
                .order_by(NotificationHistory.sent_at.desc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def create_template(db: Session, payload: NotificationTemplateCreate) -> NotificationTemplate:
        template = NotificationTemplate(**payload.model_dump())
        db.add(template)
        db.commit()
        db.refresh(template)
        return template

    @staticmethod
    def list_templates(db: Session, include_inactive: bool = True) -> list[NotificationTemplate]:
        query = select(NotificationTemplate)
        if not include_inactive:
            query = query.where(NotificationTemplate.is_active.is_(True))
        return list(db.execute(query.order_by(NotificationTemplate.template_name.asc())).scalars().all())

    @staticmethod
    def get_template(db: Session, template_id: int) -> NotificationTemplate:
        template = db.get(NotificationTemplate, template_id)
        if template is None:
            raise NotFoundError("Notification template not found.")
        return template

    @staticmethod
    def update_template(
        db: Session,
        template_id: int,
        payload: NotificationTemplateUpdate,
    ) -> NotificationTemplate:
        template = NotificationService.get_template(db, template_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(template, field, value)
        db.commit()
        db.refresh(template)
        return template

    @staticmethod
    def delete_template(db: Session, template_id: int) -> NotificationTemplate:
        template = NotificationService.get_template(db, template_id)
        db.delete(template)
        db.commit()
        return template

    @staticmethod
    def create_event_notification(
        db: Session,
        title: str,
        message: str,
        module_name: str,
        customer_id: int | None = None,
        notification_type: str = "Push",
    ) -> Notification:
        payload = NotificationCreate(
            customer_id=customer_id,
            title=title,
            message=message,
            notification_type=notification_type,  # type: ignore[arg-type]
            module_name=module_name,
        )
        return NotificationService.create_notification(db, payload)

    @staticmethod
    def run_trigger(
        db: Session,
        trigger_name: str,
        customer_id: int | None = None,
        notification_type: str = "Push",
        days: int = 30,
    ) -> list[Notification]:
        if trigger_name == "Warranty Expiry":
            return NotificationService._create_warranty_expiry_notifications(db, customer_id, notification_type, days)
        if trigger_name == "Upcoming Service":
            return NotificationService._create_upcoming_service_notifications(db, customer_id, notification_type)
        if trigger_name == "Low Stock":
            return NotificationService._create_low_stock_notifications(db, customer_id, notification_type)
        if trigger_name == "Reservation Expiry":
            return NotificationService._create_reservation_expiry_notifications(db, customer_id, notification_type, days)
        if trigger_name == "Payment Reminder":
            return NotificationService._create_payment_reminder_notifications(db, customer_id, notification_type)
        return [
            NotificationService.create_event_notification(
                db,
                title=trigger_name,
                message=f"{trigger_name} notification generated.",
                module_name=trigger_name,
                customer_id=customer_id,
                notification_type=notification_type,
            )
        ]

    @staticmethod
    def _create_warranty_expiry_notifications(
        db: Session, customer_id: int | None, notification_type: str, days: int
    ) -> list[Notification]:
        today = date.today()
        end_date = today + timedelta(days=days)
        warranties = db.execute(
            select(Warranty)
            .where(Warranty.status.in_(["Active", "active"]))
            .where(Warranty.expiry_date >= today)
            .where(Warranty.expiry_date <= end_date)
            .order_by(Warranty.expiry_date.asc())
        ).scalars()
        return [
            NotificationService.create_event_notification(
                db,
                title="Warranty Expiry",
                message=f"Warranty {warranty.warranty_number or warranty.id} expires on {warranty.expiry_date}.",
                module_name="Warranty",
                customer_id=warranty.customer_id,
                notification_type=notification_type,
            )
            for warranty in warranties
        ]

    @staticmethod
    def _create_upcoming_service_notifications(
        db: Session, customer_id: int | None, notification_type: str
    ) -> list[Notification]:
        schedules = db.execute(
            select(ServiceSchedule)
            .where(ServiceSchedule.status == "Scheduled")
            .order_by(ServiceSchedule.created_at.desc())
        ).scalars()
        return [
            NotificationService.create_event_notification(
                db,
                title="Upcoming Service",
                message=f"Service schedule {schedule.schedule_label} is pending for customer {schedule.customer_id}.",
                module_name="Service",
                customer_id=schedule.customer_id,
                notification_type=notification_type,
            )
            for schedule in schedules
        ]

    @staticmethod
    def _create_low_stock_notifications(
        db: Session, customer_id: int | None, notification_type: str
    ) -> list[Notification]:
        products = db.execute(
            select(Product)
            .where(Product.is_deleted.is_(False))
            .where(Product.is_active.is_(True))
            .where(Product.current_stock < settings.low_stock_threshold)
            .order_by(Product.current_stock.asc())
        ).scalars()
        return [
            NotificationService.create_event_notification(
                db,
                title="Low Stock",
                message=f"{product.name} stock is {product.current_stock}, below threshold {settings.low_stock_threshold}.",
                module_name="Inventory",
                customer_id=None,
                notification_type=notification_type,
            )
            for product in products
        ]

    @staticmethod
    def _create_reservation_expiry_notifications(
        db: Session, customer_id: int | None, notification_type: str, days: int
    ) -> list[Notification]:
        now = datetime.now(timezone.utc)
        end_at = now + timedelta(days=days)
        reservations = db.execute(
            select(InventoryReservation)
            .where(InventoryReservation.expiry_time.is_not(None))
            .where(InventoryReservation.expiry_time <= end_at)
            .where(InventoryReservation.status.in_(["Reserved", "Pending"]))
            .order_by(InventoryReservation.expiry_time.asc())
        ).scalars()
        return [
            NotificationService.create_event_notification(
                db,
                title="Reservation Expiry",
                message=f"Reservation {reservation.reservation_number} expires on {reservation.expiry_time}.",
                module_name="Inventory",
                customer_id=reservation.customer_id,
                notification_type=notification_type,
            )
            for reservation in reservations
        ]

    @staticmethod
    def _create_payment_reminder_notifications(
        db: Session, customer_id: int | None, notification_type: str
    ) -> list[Notification]:
        bills = db.execute(
            select(Bill)
            .where(Bill.payment_status.in_(["Pending", "Partially Paid"]))
            .order_by(Bill.created_at.desc())
        ).scalars()
        return [
            NotificationService.create_event_notification(
                db,
                title="Payment Reminder",
                message=f"Bill {bill.bill_number} has pending balance {bill.balance_amount}.",
                module_name="Billing",
                customer_id=bill.customer_id,
                notification_type=notification_type,
            )
            for bill in bills
        ]
