from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.bill import QuotationConvertRequest
from app.schemas.quotation import (
    QuotationActionResponse,
    QuotationCreate,
    QuotationCreateResponse,
    QuotationItemCreate,
    QuotationItemUpdate,
    QuotationListRead,
    QuotationRead,
    QuotationRejectRequest,
    QuotationUpdate,
)
from app.services.quotation_pdf_service import QuotationPDFService
from app.services.quotation_service import QuotationService


router = APIRouter(prefix="/quotations", tags=["Quotations"])


@router.post("", response_model=QuotationCreateResponse, status_code=status.HTTP_201_CREATED)
def create_quotation(
    payload: QuotationCreate,
    db: Session = Depends(get_db),
) -> QuotationCreateResponse:
    quotation = QuotationService.create_quotation(db, payload)
    return {"message": "Quotation created successfully.", "quotation": quotation}


@router.get("", response_model=list[QuotationListRead])
def list_quotations(db: Session = Depends(get_db)) -> list[QuotationListRead]:
    return QuotationService.list_quotations(db)


@router.get("/{quotation_id}", response_model=QuotationRead)
def get_quotation(quotation_id: int, db: Session = Depends(get_db)) -> QuotationRead:
    return QuotationService.get_quotation(db, quotation_id)


@router.put("/{quotation_id}", response_model=QuotationRead)
def update_quotation(
    quotation_id: int,
    payload: QuotationUpdate,
    db: Session = Depends(get_db),
) -> QuotationRead:
    return QuotationService.update_quotation(db, quotation_id, payload)


@router.delete("/{quotation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quotation(quotation_id: int, db: Session = Depends(get_db)) -> Response:
    QuotationService.delete_quotation(db, quotation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{quotation_id}/items", response_model=QuotationRead, status_code=status.HTTP_201_CREATED)
def add_quotation_item(
    quotation_id: int,
    payload: QuotationItemCreate,
    db: Session = Depends(get_db),
) -> QuotationRead:
    return QuotationService.add_item(db, quotation_id, payload)


@router.put("/{quotation_id}/items/{item_id}", response_model=QuotationRead)
def update_quotation_item(
    quotation_id: int,
    item_id: int,
    payload: QuotationItemUpdate,
    db: Session = Depends(get_db),
) -> QuotationRead:
    return QuotationService.update_item(db, quotation_id, item_id, payload)


@router.delete("/{quotation_id}/items/{item_id}", response_model=QuotationRead)
def delete_quotation_item(
    quotation_id: int,
    item_id: int,
    db: Session = Depends(get_db),
) -> QuotationRead:
    return QuotationService.delete_item(db, quotation_id, item_id)


@router.get("/{quotation_id}/pdf")
def get_quotation_pdf(quotation_id: int, db: Session = Depends(get_db)) -> StreamingResponse:
    quotation = QuotationService.get_quotation(db, quotation_id)
    pdf_buffer = QuotationPDFService.generate_quotation_pdf(quotation)
    filename = f"quotation-{quotation.quotation_number}.pdf"
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{quotation_id}/approve", response_model=QuotationActionResponse)
def approve_quotation(quotation_id: int, db: Session = Depends(get_db)) -> QuotationActionResponse:
    quotation, bill = QuotationService.approve_quotation(db, quotation_id)
    return {
        "message": "Quotation approved successfully.",
        "quotation": quotation,
        "bill": bill,
    }


@router.post("/{quotation_id}/reject", response_model=QuotationActionResponse)
def reject_quotation(
    quotation_id: int,
    payload: QuotationRejectRequest,
    db: Session = Depends(get_db),
) -> QuotationActionResponse:
    quotation = QuotationService.reject_quotation(db, quotation_id, payload)
    return {"message": "Quotation rejected successfully.", "quotation": quotation, "bill": None}


@router.post("/{quotation_id}/convert-to-bill", response_model=QuotationActionResponse)
def convert_quotation_to_bill(
    quotation_id: int,
    payload: QuotationConvertRequest | None = None,
    db: Session = Depends(get_db),
) -> QuotationActionResponse:
    quotation, bill = QuotationService.convert_to_bill(db, quotation_id, payload)
    return {
        "message": "Quotation converted to bill successfully.",
        "quotation": quotation,
        "bill": bill,
    }
