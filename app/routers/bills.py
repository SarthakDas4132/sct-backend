from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.bill import BillCreate, BillCreateResponse, BillListRead, BillRead
from app.services.billing_service import BillingService
from app.services.invoice_service import InvoiceService


router = APIRouter(prefix="/bills", tags=["Bills"])


@router.post("", response_model=BillCreateResponse, status_code=201)
def create_bill(payload: BillCreate, db: Session = Depends(get_db)) -> BillCreateResponse:
    bill = BillingService.create_bill(db, payload)
    return {"message": "Bill created successfully.", "bill": bill}


@router.get("", response_model=list[BillListRead])
def list_bills(db: Session = Depends(get_db)) -> list[BillListRead]:
    return BillingService.list_bills(db)


@router.get("/{bill_id}", response_model=BillRead)
def get_bill(bill_id: int, db: Session = Depends(get_db)) -> BillRead:
    return BillingService.get_bill(db, bill_id)


@router.get("/{bill_id}/invoice")
def get_invoice(bill_id: int, db: Session = Depends(get_db)) -> StreamingResponse:
    bill = BillingService.get_bill(db, bill_id)
    pdf_buffer = InvoiceService.generate_invoice_pdf(bill)
    filename = f"invoice-{bill.bill_number}.pdf"
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )

