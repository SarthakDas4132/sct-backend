from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.warranty import (
    CustomerProductCreate,
    CustomerProductRead,
    CustomerProductUpdate,
    WarrantyClaimCreate,
    WarrantyClaimRead,
    WarrantyClaimStatusUpdate,
    WarrantyDetailRead,
    WarrantyDocumentRead,
    WarrantyExpiryAlertRead,
    WarrantyRead,
)
from app.services.warranty_service import WarrantyService


router = APIRouter(prefix="/warranties", tags=["Warranties"])


@router.get("/expiring-soon", response_model=list[WarrantyExpiryAlertRead])
def list_expiring_warranties(
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
) -> list[WarrantyExpiryAlertRead]:
    return WarrantyService.list_expiring_warranties(db, days=days)


@router.post("/customer-products", response_model=CustomerProductRead, status_code=status.HTTP_201_CREATED)
def create_customer_product(
    payload: CustomerProductCreate,
    db: Session = Depends(get_db),
) -> CustomerProductRead:
    return WarrantyService.create_customer_product(db, payload)


@router.get("/customer-products", response_model=list[CustomerProductRead])
def list_customer_products(
    customer_id: int | None = None,
    product_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[CustomerProductRead]:
    return WarrantyService.list_customer_products(db, customer_id=customer_id, product_id=product_id)


@router.get("/customer-products/{customer_product_id}", response_model=CustomerProductRead)
def get_customer_product(customer_product_id: int, db: Session = Depends(get_db)) -> CustomerProductRead:
    return WarrantyService.get_customer_product(db, customer_product_id)


@router.patch("/customer-products/{customer_product_id}", response_model=CustomerProductRead)
def update_customer_product(
    customer_product_id: int,
    payload: CustomerProductUpdate,
    db: Session = Depends(get_db),
) -> CustomerProductRead:
    return WarrantyService.update_customer_product(db, customer_product_id, payload)


@router.patch("/claims/{claim_id}", response_model=WarrantyClaimRead)
def update_warranty_claim_status(
    claim_id: int,
    payload: WarrantyClaimStatusUpdate,
    db: Session = Depends(get_db),
) -> WarrantyClaimRead:
    return WarrantyService.update_warranty_claim_status(db, claim_id, payload)


@router.get("", response_model=list[WarrantyRead])
def list_warranties(db: Session = Depends(get_db)) -> list[WarrantyRead]:
    return WarrantyService.list_warranties(db)


@router.get("/{warranty_id}", response_model=WarrantyDetailRead)
def get_warranty_detail(warranty_id: int, db: Session = Depends(get_db)) -> WarrantyDetailRead:
    return WarrantyService.get_warranty_detail(db, warranty_id)


@router.post("/{warranty_id}/claims", response_model=WarrantyClaimRead, status_code=status.HTTP_201_CREATED)
def create_warranty_claim(
    warranty_id: int,
    payload: WarrantyClaimCreate,
    db: Session = Depends(get_db),
) -> WarrantyClaimRead:
    return WarrantyService.create_warranty_claim(db, warranty_id, payload)


@router.get("/{warranty_id}/claims", response_model=list[WarrantyClaimRead])
def list_warranty_claims(warranty_id: int, db: Session = Depends(get_db)) -> list[WarrantyClaimRead]:
    return WarrantyService.list_warranty_claims(db, warranty_id)


@router.post(
    "/{warranty_id}/documents",
    response_model=list[WarrantyDocumentRead],
    status_code=status.HTTP_201_CREATED,
)
def upload_warranty_documents(
    warranty_id: int,
    files: list[UploadFile] = File(..., description="One or more warranty-related documents."),
    document_type: str = Form(..., description="Document type such as invoice or warranty certificate."),
    db: Session = Depends(get_db),
) -> list[WarrantyDocumentRead]:
    return WarrantyService.add_warranty_documents(db, warranty_id, files, document_type=document_type)


@router.get("/{warranty_id}/documents", response_model=list[WarrantyDocumentRead])
def list_warranty_documents(warranty_id: int, db: Session = Depends(get_db)) -> list[WarrantyDocumentRead]:
    return WarrantyService.list_warranty_documents(db, warranty_id)
