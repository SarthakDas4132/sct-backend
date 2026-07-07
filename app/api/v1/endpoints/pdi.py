from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.pdi import (
    ProcurementPDIResponse,
    VerificationSummaryResponse,
    BarcodeScanInput,
)
from app.services.pdi_service import pdi_service

router = APIRouter()


@router.get(
    "/{procurement_id}",
    response_model=ProcurementPDIResponse,
    summary="Get Procurement Verification Details",
)
def get_procurement_verification(
    procurement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve full details of a specific procurement, its item lines, 
    individual barcodes, and current verification progress.
    """
    return pdi_service.get_pdi_verification(db, procurement_id=procurement_id)


@router.post(
    "/scan",
    status_code=status.HTTP_200_OK,
    summary="Scan and Verify a Barcode",
)
def scan_barcode(
    payload: BarcodeScanInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Mark a single barcode as verified. Checks duplicate scans and completion progress.
    """
    return pdi_service.scan_barcode(db, barcode_str=payload.barcode, status=payload.status)


@router.get(
    "/{procurement_id}/summary",
    response_model=VerificationSummaryResponse,
    summary="Get Procurement Verification Summary",
)
def get_procurement_summary(
    procurement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve counts of expected, verified, and pending barcode items.
    """
    return pdi_service.get_pdi_summary(db, procurement_id=procurement_id)


