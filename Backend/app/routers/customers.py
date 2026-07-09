from fastapi import APIRouter, Body, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.customer import (
    CustomerCreate,
    CustomerProfileRead,
    CustomerQRRead,
    CustomerQRScanRequest,
    CustomerRead,
    CustomerUpdate,
)
from app.schemas.warranty import WarrantyRead
from app.services.customer_service import CustomerService
from app.services.customer_qr_service import CustomerQRService
from app.services.warranty_service import WarrantyService


router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)) -> CustomerRead:
    return CustomerService.create_customer(db, payload)


@router.get("", response_model=list[CustomerRead])
def list_customers(db: Session = Depends(get_db)) -> list[CustomerRead]:
    return CustomerService.list_customers(db)


@router.get("/search", response_model=list[CustomerRead])
def search_customers(mobile: str = Query(min_length=2), db: Session = Depends(get_db)) -> list[CustomerRead]:
    return CustomerService.search_by_mobile(db, mobile)


@router.post("/{customer_id}/generate-qr", response_model=CustomerQRRead)
def generate_customer_qr(
    customer_id: int,
    payload: dict[str, object] | None = Body(default=None),
    db: Session = Depends(get_db),
) -> CustomerQRRead:
    del payload
    return CustomerQRService.serialize_customer_qr(CustomerQRService.generate_customer_qr(db, customer_id))


@router.get("/{customer_id}/qr", response_model=CustomerQRRead)
def get_customer_qr(customer_id: int, db: Session = Depends(get_db)) -> CustomerQRRead:
    return CustomerQRService.serialize_customer_qr(CustomerQRService.get_customer_qr(db, customer_id))


@router.post("/scan-qr", response_model=CustomerProfileRead)
def scan_customer_qr(payload: CustomerQRScanRequest, db: Session = Depends(get_db)) -> CustomerProfileRead:
    return CustomerQRService.scan_customer_qr(db, payload.qr_value)


@router.get("/by-qr/{qr_code}", response_model=CustomerProfileRead)
def get_customer_by_qr(qr_code: str, db: Session = Depends(get_db)) -> CustomerProfileRead:
    return CustomerQRService.get_customer_by_qr_code(db, qr_code)


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int, db: Session = Depends(get_db)) -> CustomerRead:
    return CustomerService.get_customer(db, customer_id)


@router.put("/{customer_id}", response_model=CustomerRead)
def update_customer(
    customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db)
) -> CustomerRead:
    return CustomerService.update_customer(db, customer_id, payload)


@router.get("/{customer_id}/profile", response_model=CustomerProfileRead)
def get_customer_profile(customer_id: int, db: Session = Depends(get_db)) -> CustomerProfileRead:
    return CustomerService.get_profile(db, customer_id)


@router.get("/{customer_id}/warranties", response_model=list[WarrantyRead])
def get_customer_warranties(customer_id: int, db: Session = Depends(get_db)) -> list[WarrantyRead]:
    CustomerService.get_customer(db, customer_id)
    return WarrantyService.get_customer_warranties(db, customer_id)
