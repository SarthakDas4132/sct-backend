import os
import shutil
import uuid
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.models.mechanic import Mechanic as MechanicModel
from app.models.notification import Notification as NotificationModel
from app.schemas.branch import Branch, BranchCreate
from app.schemas.customer import Customer, CustomerCreate
from app.schemas.tractor import Tractor, TractorCreate
from app.schemas.mechanic import Mechanic, MechanicCreate, MechanicUpdate
from app.schemas.service_request import ServiceRequest, ServiceRequestCreate, ServiceRequestStatusUpdate
from app.schemas.notification import Notification
from app.schemas.job_card import (
    JobCard as JobCardSchema, 
    JobCardStatusUpdate, 
    JobCardInspectionUpdate, 
    JobCardUpdate,
    JobCardPart,
    JobCardPartCreate,
    JobCardAttachment,
    JobCardTimeline
)

from app.repositories.branch import branch_repo
from app.repositories.customer import customer_repo
from app.repositories.tractor import tractor_repo
from app.repositories.mechanic import mechanic_repo
from app.repositories.service_request import service_request_repo
from app.repositories.job_card import (
    job_card_repo,
    job_card_part_repo,
    job_card_attachment_repo,
    job_card_timeline_repo,
)

from app.services.service_request import service_request_service
from app.services.job_card import job_card_service
from app.service.service_execution.services.service_execution import service_execution_service
from app.service.feedback.services.closure import job_closure_service

router = APIRouter()

UPLOAD_DIR = "uploads/job_cards"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Branch Routes ---

@router.post("/branches", response_model=Branch, status_code=status.HTTP_201_CREATED)
def create_branch(branch_in: BranchCreate, db: Session = Depends(get_db)):
    db_branch = branch_repo.get_by_name(db, name=branch_in.name)
    if db_branch:
        raise HTTPException(status_code=400, detail="Branch with this name already exists.")
    return branch_repo.create(db, obj_in=branch_in)

@router.get("/branches", response_model=List[Branch])
def list_branches(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return branch_repo.get_multi(db, skip=skip, limit=limit)


# --- Customer Routes ---

@router.post("/customers", response_model=Customer, status_code=status.HTTP_201_CREATED)
def create_customer(customer_in: CustomerCreate, db: Session = Depends(get_db)):
    return customer_repo.create(db, obj_in=customer_in)

@router.get("/customers", response_model=List[Customer])
def list_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return customer_repo.get_multi(db, skip=skip, limit=limit)


# --- Tractor Routes ---

@router.post("/tractors", response_model=Tractor, status_code=status.HTTP_201_CREATED)
def create_tractor(tractor_in: TractorCreate, db: Session = Depends(get_db)):
    db_tractor = tractor_repo.get_by_registration_number(db, registration_number=tractor_in.registration_number)
    if db_tractor:
        raise HTTPException(status_code=400, detail="Tractor with this registration number already exists.")
    return tractor_repo.create(db, obj_in=tractor_in)

@router.get("/tractors", response_model=List[Tractor])
def list_tractors(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return tractor_repo.get_multi(db, skip=skip, limit=limit)


# --- Mechanic Routes ---

@router.post("/mechanics", response_model=Mechanic, status_code=status.HTTP_201_CREATED)
def create_mechanic(mechanic_in: MechanicCreate, db: Session = Depends(get_db)):
    db_mech = mechanic_repo.get_by_employee_code(db, employee_code=mechanic_in.employee_code)
    if db_mech:
        raise HTTPException(status_code=400, detail="Mechanic with this employee code already exists.")
    return mechanic_repo.create(db, obj_in=mechanic_in)

@router.get("/mechanics", response_model=List[Mechanic])
def list_mechanics(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return mechanic_repo.get_multi(db, skip=skip, limit=limit)


# --- Mechanic Dashboard ---

class MechanicDashboardJob(BaseModel):
    job_card_id: UUID
    job_card_number: str
    customer_name: str
    village: str
    phone: str
    complaint: str
    assigned_time: datetime
    job_status: str

class MechanicDashboardResponse(BaseModel):
    mechanic_id: UUID
    mechanic_name: str
    branch_name: str
    active_jobs_count: int
    jobs: List[MechanicDashboardJob]

@router.get("/mechanics/{mechanic_id}/dashboard", response_model=MechanicDashboardResponse)
def get_mechanic_dashboard(mechanic_id: UUID, db: Session = Depends(get_db)):
    mechanic = mechanic_repo.get(db, id=mechanic_id)
    if not mechanic:
        raise HTTPException(status_code=404, detail="Mechanic not found")

    job_cards = job_card_repo.get_today_by_mechanic(db, mechanic_id=mechanic_id)
    
    dashboard_jobs = []
    for jc in job_cards:
        dashboard_jobs.append(
            MechanicDashboardJob(
                job_card_id=jc.id,
                job_card_number=jc.job_card_number,
                customer_name=jc.customer.name if jc.customer else "Unknown",
                village=jc.customer.village if jc.customer else "Unknown",
                phone=jc.customer.phone if jc.customer else "Unknown",
                complaint=jc.complaint,
                assigned_time=jc.assigned_at,
                job_status=jc.status
            )
        )

    return MechanicDashboardResponse(
        mechanic_id=mechanic.id,
        mechanic_name=mechanic.name,
        branch_name=mechanic.branch.name if mechanic.branch else "Unknown",
        active_jobs_count=mechanic.current_active_jobs,
        jobs=dashboard_jobs
    )

@router.get("/mechanics/{mechanic_id}/notifications", response_model=List[Notification])
def get_mechanic_notifications(mechanic_id: UUID, db: Session = Depends(get_db)):
    mechanic = mechanic_repo.get(db, id=mechanic_id)
    if not mechanic:
        raise HTTPException(status_code=404, detail="Mechanic not found")
        
    notifications = db.query(NotificationModel).filter(
        NotificationModel.mechanic_id == mechanic_id
    ).order_by(NotificationModel.created_at.desc()).all()
    
    return notifications


# --- Service Request Routes ---

@router.post("/service-requests", response_model=ServiceRequest, status_code=status.HTTP_201_CREATED)
def create_service_request(request_in: ServiceRequestCreate, db: Session = Depends(get_db)):
    try:
        return service_request_service.create_service_request(db, request_in=request_in)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating service request: {str(e)}")

@router.get("/service-requests", response_model=List[ServiceRequest])
def list_service_requests(status: str | None = None, db: Session = Depends(get_db)):
    if status:
        return service_request_repo.get_by_status(db, status=status)
    return service_request_repo.get_multi(db)

@router.patch("/service-requests/{request_id}", response_model=ServiceRequest)
def update_service_request_status(
    request_id: UUID, 
    status_update: ServiceRequestStatusUpdate, 
    db: Session = Depends(get_db)
):
    updated_req = service_request_service.update_request_status(db, request_id=request_id, status=status_update.status)
    if not updated_req:
        raise HTTPException(status_code=404, detail="Service Request not found")
    return updated_req


# --- Aliased /job-cards Routes (Backward Compatibility) ---

@router.get("/job-cards", response_model=List[JobCardSchema])
def list_job_cards_legacy(db: Session = Depends(get_db)):
    return job_card_repo.get_multi(db)

@router.get("/job-cards/{job_card_id}", response_model=JobCardSchema)
def get_job_card_legacy(job_card_id: UUID, db: Session = Depends(get_db)):
    jc = job_card_repo.get(db, id=job_card_id)
    if not jc:
        raise HTTPException(status_code=404, detail="Job Card not found")
    return jc

@router.patch("/job-cards/{job_card_id}/status", response_model=JobCardSchema)
def update_job_card_status_legacy(
    job_card_id: UUID, 
    status_update: JobCardStatusUpdate, 
    db: Session = Depends(get_db)
):
    return job_card_service.update_job_card_status(db, job_card_id=job_card_id, status_name=status_update.status)


# ==========================================
# --- Phase 2: Job Card Module REST Routes ---
# ==========================================

@router.get("/jobcards", response_model=List[JobCardSchema])
def list_job_cards(db: Session = Depends(get_db)):
    return job_card_repo.get_multi(db)

@router.get("/jobcards/{id}", response_model=JobCardSchema)
def get_job_card(id: UUID, db: Session = Depends(get_db)):
    jc = job_card_repo.get(db, id=id)
    if not jc:
        raise HTTPException(status_code=404, detail="Job Card not found")
    return jc

@router.patch("/jobcards/{id}", response_model=JobCardSchema)
def update_job_card(
    id: UUID, 
    card_update: JobCardUpdate, 
    admin_override: bool = False, 
    db: Session = Depends(get_db)
):
    return job_card_service.update_job_card(db, job_card_id=id, job_card_update=card_update, admin_override=admin_override)

@router.patch("/jobcards/{id}/status", response_model=JobCardSchema)
def update_job_card_status(
    id: UUID, 
    status_update: JobCardStatusUpdate, 
    admin_override: bool = False, 
    db: Session = Depends(get_db)
):
    status_name = status_update.status
    if status_name == "Service Started":
        return service_execution_service.start(db, job_card_id=id, admin_override=admin_override)
    elif status_name == "Closed":
        return job_closure_service.close_job(db, job_card_id=id, admin_override=admin_override)
        
    return job_card_service.update_job_card_status(db, job_card_id=id, status_name=status_name, admin_override=admin_override)

@router.patch("/jobcards/{id}/inspection", response_model=JobCardSchema)
def update_job_card_inspection(
    id: UUID, 
    inspection_update: JobCardInspectionUpdate, 
    admin_override: bool = False, 
    db: Session = Depends(get_db)
):
    return job_card_service.update_job_card_inspection(db, job_card_id=id, inspection_in=inspection_update, admin_override=admin_override)


# --- Required Parts Routes ---

@router.post("/jobcards/{id}/parts", response_model=JobCardPart, status_code=status.HTTP_201_CREATED)
def add_required_part(
    id: UUID, 
    part_in: JobCardPartCreate, 
    admin_override: bool = False, 
    db: Session = Depends(get_db)
):
    return job_card_service.add_required_part(db, job_card_id=id, part_in=part_in, admin_override=admin_override)

@router.get("/jobcards/{id}/parts", response_model=List[JobCardPart])
def get_required_parts(id: UUID, db: Session = Depends(get_db)):
    jc = job_card_repo.get(db, id=id)
    if not jc:
        raise HTTPException(status_code=404, detail="Job Card not found")
    return job_card_part_repo.get_by_job_card(db, job_card_id=id)

@router.delete("/jobcards/{id}/parts/{part_id}", response_model=JobCardPart)
def remove_required_part(
    id: UUID, 
    part_id: UUID, 
    admin_override: bool = False, 
    db: Session = Depends(get_db)
):
    return job_card_service.remove_required_part(db, job_card_id=id, part_id=part_id, admin_override=admin_override)


# --- Attachments Routes ---

@router.post("/jobcards/{id}/attachments", response_model=JobCardAttachment, status_code=status.HTTP_201_CREATED)
def add_attachment(
    id: UUID,
    file: UploadFile = File(...),
    attachment_type: str = Form(...), # Before Image, After Image, Video, Document
    admin_override: bool = False,
    db: Session = Depends(get_db)
):
    # Ensure uploads folder exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    file_uuid = uuid.uuid4()
    extension = os.path.splitext(file.filename)[1]
    saved_filename = f"{file_uuid}{extension}"
    file_path = os.path.join(UPLOAD_DIR, saved_filename)
    
    # Save the file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return job_card_service.add_attachment(
        db, 
        job_card_id=id, 
        file_path=file_path, 
        file_name=file.filename, 
        attachment_type=attachment_type, 
        admin_override=admin_override
    )

@router.get("/jobcards/{id}/attachments", response_model=List[JobCardAttachment])
def get_attachments(id: UUID, db: Session = Depends(get_db)):
    jc = job_card_repo.get(db, id=id)
    if not jc:
        raise HTTPException(status_code=404, detail="Job Card not found")
    return job_card_attachment_repo.get_by_job_card(db, job_card_id=id)


# --- Timeline Routes ---

@router.get("/jobcards/{id}/timeline", response_model=List[JobCardTimeline])
def get_timeline(id: UUID, db: Session = Depends(get_db)):
    jc = job_card_repo.get(db, id=id)
    if not jc:
        raise HTTPException(status_code=404, detail="Job Card not found")
    return job_card_timeline_repo.get_by_job_card(db, job_card_id=id)


# --- Mount Material Issue Module Routers ---
from app.material_issue.routes.spare_part import router as spare_part_router
from app.material_issue.routes.material_issue import router as material_issue_router
from app.service.routes import router as service_router

router.include_router(spare_part_router)
router.include_router(material_issue_router)
router.include_router(service_router)

