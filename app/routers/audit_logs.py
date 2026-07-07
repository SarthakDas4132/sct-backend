from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.audit_log import AuditLogResponse, AuditLogListResponse
from app.services.audit_log_service import AuditLogService


router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=list[AuditLogListResponse])
def get_audit_logs(
    customer_id: int | None = None,
    module_name: str | None = None,
    action: str | None = None,
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[AuditLogListResponse]:
    return AuditLogService.list_logs(
        db,
        customer_id=customer_id,
        module_name=module_name,
        action=action,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/export")
def export_audit_logs(
    customer_id: int | None = None,
    module_name: str | None = None,
    action: str | None = None,
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    logs = AuditLogService.list_logs(
        db,
        customer_id=customer_id,
        module_name=module_name,
        action=action,
        start_date=start_date,
        end_date=end_date,
    )
    csv_data = AuditLogService.export_csv(logs)
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="audit-logs.csv"'},
    )


@router.get("/date-range", response_model=list[AuditLogListResponse])
def get_logs_by_date_range(
    start_date: datetime,
    end_date: datetime,
    db: Session = Depends(get_db),
) -> list[AuditLogListResponse]:
    return AuditLogService.list_logs(db, start_date=start_date, end_date=end_date)





@router.get("/customer/{customer_id}", response_model=list[AuditLogListResponse])
def get_logs_by_customer(customer_id: int, db: Session = Depends(get_db)) -> list[AuditLogListResponse]:
    return AuditLogService.list_logs(db, customer_id=customer_id)


@router.get("/module/{module_name}", response_model=list[AuditLogListResponse])
def get_logs_by_module(module_name: str, db: Session = Depends(get_db)) -> list[AuditLogListResponse]:
    return AuditLogService.list_logs(db, module_name=module_name)


@router.get("/action/{action}", response_model=list[AuditLogListResponse])
def get_logs_by_action(action: str, db: Session = Depends(get_db)) -> list[AuditLogListResponse]:
    return AuditLogService.list_logs(db, action=action)


@router.get("/{audit_log_id}", response_model=AuditLogResponse)
def get_audit_log(audit_log_id: int, db: Session = Depends(get_db)) -> AuditLogResponse:
    return AuditLogService.get_log(db, audit_log_id)
