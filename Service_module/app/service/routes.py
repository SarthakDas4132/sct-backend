import os
import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.job_card import JobCard
from app.service.service_execution.services.service_execution import service_execution_service
from app.service.service_execution.schemas.service_execution import JobCardComplete
from app.service.media.models.job_media import JobMedia
from app.service.media.repositories.media import job_media_repo
from app.service.media.schemas.media import JobMediaResponse
from app.service.parts_consumption.services.parts_consumption import parts_consumption_service
from app.service.parts_consumption.schemas.parts_consumption import PartsConsumptionUpdate
from app.material_issue.models.material_issue_item import MaterialIssueItem
from app.service.billing.services.billing import billing_service
from app.service.invoice.models.invoice import Invoice
from app.service.invoice.schemas.invoice import InvoiceCreate, PaymentRecord, InvoiceResponse
from app.service.feedback.services.closure import job_closure_service
from app.service.feedback.services.feedback import feedback_service
from app.service.feedback.schemas.feedback import FeedbackCreate, FeedbackResponse
from app.service.history.services.history import service_history_service

router = APIRouter()

# UPLOAD_DIR configuration
UPLOAD_DIR = "uploads/media"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ----------------------------------------
# 1. Service Execution (Module 1)
# ----------------------------------------

@router.patch("/jobcards/{id}/arrived", response_model=dict)
def mark_arrived(id: uuid.UUID, db: Session = Depends(get_db)):
    jc = service_execution_service.arrived(db, job_card_id=id)
    return {"status": "success", "message": "Mechanic has arrived at customer location.", "job_card_status": jc.status}

@router.patch("/jobcards/{id}/start", response_model=dict)
def start_service(id: uuid.UUID, db: Session = Depends(get_db)):
    jc = service_execution_service.start(db, job_card_id=id)
    return {"status": "success", "message": "Service started successfully.", "job_card_status": jc.status, "started_at": jc.started_at}

@router.patch("/jobcards/{id}/progress", response_model=dict)
def mark_progress(id: uuid.UUID, db: Session = Depends(get_db)):
    jc = service_execution_service.progress(db, job_card_id=id)
    return {"status": "success", "message": "Job is now in progress.", "job_card_status": jc.status}

@router.patch("/jobcards/{id}/complete", response_model=dict)
def complete_service(id: uuid.UUID, complete_in: JobCardComplete, db: Session = Depends(get_db)):
    jc = service_execution_service.complete(db, job_card_id=id, complete_in=complete_in)
    return {
        "status": "success",
        "message": "Service completed successfully.",
        "job_card_status": jc.status,
        "completed_at": jc.completed_at,
        "actual_service_duration": jc.actual_service_duration
    }

# ----------------------------------------
# 2. Media Upload (Module 2)
# ----------------------------------------

@router.post("/jobcards/{id}/media", response_model=JobMediaResponse, status_code=status.HTTP_201_CREATED)
def upload_media(
    id: uuid.UUID,
    media_type: str = Form(..., description="Before Image, After Image, Video, Document"),
    uploaded_by: str = Form("Mechanic"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Verify job card exists and is not closed
    from app.repositories.job_card import job_card_repo
    jc = job_card_repo.get(db, id=id)
    if not jc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job Card not found.")
    from app.services.job_card import job_card_service
    job_card_service.check_closed_lock(jc)

    # Save file locally
    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{id}_{uuid.uuid4().hex}{file_ext}"
    local_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(local_path, "wb") as buffer:
        buffer.write(file.file.read())

    # Save to db
    media_obj = JobMedia(
        job_card_id=id,
        media_type=media_type,
        file_path=local_path,
        uploaded_by=uploaded_by
    )
    db.add(media_obj)
    db.commit()
    db.refresh(media_obj)

    # Timeline event
    job_card_service.add_timeline_event(db, id, jc.status, f"Media Uploaded: {file.filename} ({media_type}).")
    db.commit()

    return media_obj

@router.get("/jobcards/{id}/media", response_model=List[JobMediaResponse])
def get_media(id: uuid.UUID, db: Session = Depends(get_db)):
    return db.query(JobMedia).filter(JobMedia.job_card_id == id).all()

@router.delete("/media/{media_id}", response_model=dict)
def delete_media(media_id: uuid.UUID, db: Session = Depends(get_db)):
    media = job_media_repo.get(db, id=media_id)
    if not media:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media reference not found.")

    # Check job card lock
    from app.repositories.job_card import job_card_repo
    jc = job_card_repo.get(db, id=media.job_card_id)
    if jc:
        from app.services.job_card import job_card_service
        job_card_service.check_closed_lock(jc)

    # Remove local file if exists
    if os.path.exists(media.file_path):
        try:
            os.remove(media.file_path)
        except Exception:
            pass

    db.delete(media)
    if jc:
        job_card_service.add_timeline_event(db, jc.id, jc.status, f"Media Deleted (Type: {media.media_type}).")
    db.commit()

    return {"status": "success", "message": "Media deleted successfully."}

# ----------------------------------------
# 3. Parts Consumption (Module 3)
# ----------------------------------------

@router.patch("/material-slips/{slip_id}/items/{item_id}/consumption", response_model=dict)
def record_part_consumption(
    slip_id: uuid.UUID,
    item_id: uuid.UUID,
    consumption_in: PartsConsumptionUpdate,
    db: Session = Depends(get_db)
):
    item = parts_consumption_service.record_consumption(
        db, slip_id=slip_id, item_id=item_id, consumption_in=consumption_in
    )
    return {
        "status": "success",
        "message": f"Recorded consumption for item '{item.item_name}'.",
        "consumed_quantity": item.consumed_quantity,
        "returned_quantity": item.returned_quantity
    }

# ----------------------------------------
# 4. Invoicing & Billing (Module 4)
# ----------------------------------------

@router.post("/billing/invoice", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def generate_invoice(invoice_in: InvoiceCreate, db: Session = Depends(get_db)):
    return billing_service.generate_invoice(db, invoice_in=invoice_in)

@router.get("/billing/invoice/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: uuid.UUID, db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found.")
    return invoice

@router.patch("/billing/payment", response_model=InvoiceResponse)
def record_payment(payment_in: PaymentRecord, db: Session = Depends(get_db)):
    return billing_service.record_payment(db, payment_in=payment_in)

@router.get("/billing/history", response_model=List[InvoiceResponse])
def get_invoice_history(
    customer_id: Optional[uuid.UUID] = None,
    mechanic_id: Optional[uuid.UUID] = None,
    branch_id: Optional[uuid.UUID] = None,
    db: Session = Depends(get_db)
):
    return billing_service.get_history(db, customer_id=customer_id, mechanic_id=mechanic_id, branch_id=branch_id)

# ----------------------------------------
# 5. Job Closure (Module 6)
# ----------------------------------------

@router.patch("/jobcards/{id}/close", response_model=dict)
def close_job(id: uuid.UUID, db: Session = Depends(get_db)):
    jc = job_closure_service.close_job(db, job_card_id=id)
    return {"status": "success", "message": "Job Card closed and archived.", "job_card_status": jc.status}

# ----------------------------------------
# 6. Customer Feedback (Module 7)
# ----------------------------------------

@router.post("/jobcards/{id}/feedback", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def submit_feedback(id: uuid.UUID, feedback_in: FeedbackCreate, db: Session = Depends(get_db)):
    return feedback_service.submit_feedback(db, job_card_id=id, feedback_in=feedback_in)

@router.get("/jobcards/{id}/feedback", response_model=FeedbackResponse)
def get_feedback(id: uuid.UUID, db: Session = Depends(get_db)):
    return feedback_service.get_feedback(db, job_card_id=id)

# ----------------------------------------
# 7. Service History (Module 8)
# ----------------------------------------

@router.get("/customers/{customer_id}/service-history", response_model=List[dict])
def get_customer_history(customer_id: uuid.UUID, db: Session = Depends(get_db)):
    return service_history_service.get_customer_service_history(db, customer_id=customer_id)
