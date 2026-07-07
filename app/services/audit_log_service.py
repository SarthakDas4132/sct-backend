import csv
from datetime import datetime
from io import StringIO
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.audit_log import AuditLog


class AuditLogService:
    @staticmethod
    def create_log(
        db: Session,
        *,
        customer_id: int | None = None,
        module_name: str | None,
        action: str,
        entity_name: str | None,
        entity_id: str | None,
        request_method: str,
        endpoint: str,
        ip_address: str | None,
        status_code: int | None,
        old_value: dict[str, Any] | None = None,
        new_value: dict[str, Any] | None = None,
    ) -> AuditLog:
        audit_log = AuditLog(
            customer_id=customer_id,
            module_name=module_name,
            action=action,
            entity_name=entity_name,
            entity_id=entity_id,
            request_method=request_method,
            endpoint=endpoint,
            ip_address=ip_address,
            status_code=status_code,
            old_value=old_value,
            new_value=new_value,
        )
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        return audit_log

    @staticmethod
    def list_logs(
        db: Session,
        *,
        customer_id: int | None = None,
        module_name: str | None = None,
        action: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[AuditLog]:
        query = select(AuditLog)
        if customer_id is not None:
            query = query.where(AuditLog.customer_id == customer_id)
        if module_name:
            query = query.where(AuditLog.module_name == module_name)
        if action:
            query = query.where(AuditLog.action == action)
        if start_date:
            query = query.where(AuditLog.created_at >= start_date)
        if end_date:
            query = query.where(AuditLog.created_at <= end_date)
        return list(db.execute(query.order_by(AuditLog.created_at.desc())).scalars().all())

    @staticmethod
    def get_log(db: Session, audit_log_id: int) -> AuditLog:
        audit_log = db.get(AuditLog, audit_log_id)
        if audit_log is None:
            raise NotFoundError("Audit log not found.")
        return audit_log

    @staticmethod
    def export_csv(logs: list[AuditLog]) -> str:
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "id",
                "customer_id",
                "module_name",
                "action",
                "entity_name",
                "entity_id",
                "request_method",
                "endpoint",
                "ip_address",
                "status_code",
                "created_at",
            ]
        )
        for log in logs:
            writer.writerow(
                [
                    log.id,
                    log.customer_id,
                    log.module_name,
                    log.action,
                    log.entity_name,
                    log.entity_id,
                    log.request_method,
                    log.endpoint,
                    log.ip_address,
                    log.status_code,
                    log.created_at.isoformat() if log.created_at else "",
                ]
            )
        return output.getvalue()
