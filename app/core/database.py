<<<<<<< HEAD
from collections.abc import Generator
import contextvars
from datetime import date, datetime
from decimal import Decimal
import json
from typing import Any

from sqlalchemy import create_engine, event, inspect, insert
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# Context variable to hold current HTTP request metadata (set by middleware)
audit_context: contextvars.ContextVar[dict[str, Any] | None] = contextvars.ContextVar("audit_context", default=None)


class Base(DeclarativeBase):
    pass


engine = create_engine(
    settings.database_url,
    echo=settings.database_echo,
    future=True,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def serialize_val(val: Any) -> Any:
    if val is None:
        return None
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, Decimal):
        return float(val)
    try:
        json.dumps(val)
        return val
    except (TypeError, OverflowError):
        return str(val)


def model_to_dict(obj: Any) -> dict[str, Any]:
    ins = inspect(obj)
    data = {}
    for col in ins.mapper.column_attrs:
        data[col.key] = serialize_val(getattr(obj, col.key))
    return data


def get_old_and_new_dicts(obj: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    ins = inspect(obj)
    old_dict = {}
    new_dict = {}
    for col in ins.mapper.column_attrs:
        history = ins.attrs[col.key].history
        current_val = getattr(obj, col.key)
        if history.has_changes() and history.deleted:
            old_val = history.deleted[0]
        else:
            old_val = current_val
        old_dict[col.key] = serialize_val(old_val)
        new_dict[col.key] = serialize_val(current_val)
    return old_dict, new_dict


MODULE_NAME_MAPPING = {
    "Product": "Products",
    "ProductImage": "Products",
    "ProductSpecification": "Products",
    "ProductQR": "Products",
    "Accessory": "Products",
    
    "Customer": "Customers",
    "CustomerQR": "Customers",
    
    "Warehouse": "Warehouse",
    "InventoryMovement": "Inventory",
    "StockTransfer": "Inventory",
    "InventoryReservation": "Inventory",
    
    "Bill": "Billing",
    "BillItem": "Billing",
    
    "Quotation": "Quotation",
    "QuotationItem": "Quotation",
    
    "ServiceRecord": "Service",
    "ServiceSchedule": "Service",
    
    "Warranty": "Warranty",
    "CustomerProduct": "Warranty",
    "WarrantyClaim": "Warranty",
    "WarrantyDocument": "Warranty",
    
    "User": "Users",
}


@event.listens_for(Session, "before_flush")
def receive_before_flush(session: Session, flush_context: Any, instances: Any) -> None:
    if getattr(session, "_logging_audit", False):
        return

    ctx = audit_context.get() or {
        "customer_id": None,
        "ip_address": None,
        "request_method": "system",
        "endpoint": "internal",
    }

    # Import models locally to avoid circular dependency
    from app.models.notification import Notification

    pending_logs = []
    notifications_to_add = []

    # 1. Process inserts (session.new)
    for obj in session.new:
        if obj.__class__.__name__ == "AuditLog":
            continue
        entity_name = obj.__class__.__name__
        if entity_name in {"Notification", "NotificationHistory"}:
            continue
            
        pending_logs.append({
            "obj": obj,
            "customer_id": ctx.get("customer_id") or getattr(obj, "customer_id", None),
            "module_name": MODULE_NAME_MAPPING.get(entity_name, entity_name),
            "action": "Create",
            "entity_name": entity_name,
            "request_method": ctx.get("request_method"),
            "endpoint": ctx.get("endpoint"),
            "ip_address": ctx.get("ip_address"),
            "status_code": 200,
            "old_value": None,
            "new_value": None,  # Computed late in after_flush to capture defaults & ids
        })

        # Check for automatic notifications
        if entity_name == "Customer":
            notifications_to_add.append(
                Notification(
                    customer=obj,
                    title="New Customer Registration",
                    message="A new customer was registered.",
                    module_name="Customers",
                    notification_type="Push",
                    status="Pending",
                )
            )
        elif entity_name == "Bill":
            notifications_to_add.append(
                Notification(
                    customer_id=obj.customer_id,
                    title="Billing Completed",
                    message="A bill was completed successfully.",
                    module_name="Billing",
                    notification_type="Push",
                    status="Pending",
                )
            )
        elif entity_name == "StockTransfer":
            notifications_to_add.append(
                Notification(
                    title="Inventory Transfer",
                    message="An inventory transfer was created.",
                    module_name="Inventory",
                    notification_type="Push",
                    status="Pending",
                )
            )

    # 2. Process updates (session.dirty)
    for obj in session.dirty:
        if obj.__class__.__name__ == "AuditLog":
            continue
        entity_name = obj.__class__.__name__
        if entity_name in {"Notification", "NotificationHistory"}:
            continue

        ins = inspect(obj)
        has_changes = False
        for col in ins.mapper.column_attrs:
            if ins.attrs[col.key].history.has_changes():
                has_changes = True
                break
        if not has_changes:
            continue

        old_val, new_val = get_old_and_new_dicts(obj)

        pending_logs.append({
            "obj": obj,
            "customer_id": ctx.get("customer_id") or getattr(obj, "customer_id", None),
            "module_name": MODULE_NAME_MAPPING.get(entity_name, entity_name),
            "action": "Update",
            "entity_name": entity_name,
            "request_method": ctx.get("request_method"),
            "endpoint": ctx.get("endpoint"),
            "ip_address": ctx.get("ip_address"),
            "status_code": 200,
            "old_value": old_val,
            "new_value": new_val,
        })

        # Check for automatic notifications (e.g. Quotation Approved)
        if entity_name == "Quotation":
            status_history = ins.attrs["status"].history
            if status_history.has_changes() and getattr(obj, "status") == "Approved":
                notifications_to_add.append(
                    Notification(
                        customer_id=obj.customer_id,
                        title="Quotation Approved",
                        message="A quotation was approved.",
                        module_name="Quotation",
                        notification_type="Push",
                        status="Pending",
                    )
                )

    # 3. Process deletes (session.deleted)
    for obj in session.deleted:
        if obj.__class__.__name__ == "AuditLog":
            continue
        entity_name = obj.__class__.__name__
        if entity_name in {"Notification", "NotificationHistory"}:
            continue

        old_val = model_to_dict(obj)

        pending_logs.append({
            "obj": obj,
            "customer_id": ctx.get("customer_id") or getattr(obj, "customer_id", None),
            "module_name": MODULE_NAME_MAPPING.get(entity_name, entity_name),
            "action": "Delete",
            "entity_name": entity_name,
            "request_method": ctx.get("request_method"),
            "endpoint": ctx.get("endpoint"),
            "ip_address": ctx.get("ip_address"),
            "status_code": 200,
            "old_value": old_val,
            "new_value": None,
        })

    if notifications_to_add:
        session._logging_audit = True
        try:
            for notif in notifications_to_add:
                session.add(notif)
        finally:
            session._logging_audit = False

    if pending_logs:
        if not hasattr(session, "_pending_audit_logs"):
            session._pending_audit_logs = []
        session._pending_audit_logs.extend(pending_logs)


@event.listens_for(Session, "after_flush")
def receive_after_flush(session: Session, flush_context: Any) -> None:
    if getattr(session, "_logging_audit", False):
        return

    pending_logs = getattr(session, "_pending_audit_logs", None)
    if pending_logs:
        session._pending_audit_logs = []
        session._logging_audit = True
        try:
            from app.models.audit_log import AuditLog
            values_list = []
            for log_data in pending_logs:
                obj = log_data.pop("obj")
                ins = inspect(obj)
                entity_id = str(getattr(obj, ins.mapper.primary_key[0].name)) if ins.mapper.primary_key else None
                
                # Compute new_value for inserts now that default columns and IDs are resolved
                new_value = log_data["new_value"]
                if log_data["action"] == "Create" and new_value is None:
                    new_value = model_to_dict(obj)
                
                values_list.append({
                    "customer_id": log_data["customer_id"],
                    "module_name": log_data["module_name"],
                    "action": log_data["action"],
                    "entity_name": log_data["entity_name"],
                    "entity_id": entity_id,
                    "request_method": log_data["request_method"],
                    "endpoint": log_data["endpoint"],
                    "ip_address": log_data["ip_address"],
                    "status_code": log_data["status_code"],
                    "old_value": log_data["old_value"],
                    "new_value": new_value,
                })
            if values_list:
                session.execute(
                    insert(AuditLog),
                    values_list
                )
        finally:
            session._logging_audit = False

=======
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

# If SQLite, enforce foreign key constraints
if settings.DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """FastAPI dependency that provides a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
>>>>>>> 8e92e3e1a77976101eee7ce21bf024e3038a07ea
