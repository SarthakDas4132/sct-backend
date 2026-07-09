from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.bill import (
    BillCreate,
    BillCreateResponse,
    BillListRead,
    BillRead,
    FinanceCompanyCreate,
    FinanceCompanyRead,
)
from app.services.billing_service import BillingService
from app.services.invoice_service import InvoiceService
from app.utils.qr import generate_qr_png


router = APIRouter(prefix="/bills", tags=["Bills"])


@router.post("", response_model=BillCreateResponse, status_code=201)
def create_bill(payload: BillCreate, db: Session = Depends(get_db)) -> BillCreateResponse:
    bill = BillingService.create_bill(db, payload)
    return {"message": "Bill created successfully.", "bill": bill}


@router.post("/finance-companies", response_model=FinanceCompanyRead, status_code=201)
def create_finance_company(
    payload: FinanceCompanyCreate,
    db: Session = Depends(get_db),
) -> FinanceCompanyRead:
    return BillingService.create_finance_company(db, payload)


@router.get("/finance-companies", response_model=list[FinanceCompanyRead])
def list_finance_companies(db: Session = Depends(get_db)) -> list[FinanceCompanyRead]:
    return BillingService.list_finance_companies(db)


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


@router.get("/{bill_id}/invoice/qr")
def get_invoice_qr(bill_id: int, db: Session = Depends(get_db)) -> StreamingResponse:
    bill = BillingService.get_bill(db, bill_id)
    qr_buffer = generate_qr_png(InvoiceService._build_qr_payload(bill))
    qr_buffer.seek(0)
    return StreamingResponse(
        qr_buffer,
        media_type="image/png",
        headers={"Content-Disposition": f'inline; filename="invoice-qr-{bill.bill_number}.png"'},
    )
