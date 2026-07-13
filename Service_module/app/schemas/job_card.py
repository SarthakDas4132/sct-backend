from datetime import datetime, date
from uuid import UUID
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field

# --- Spare Parts Schemas ---
class JobCardPartBase(BaseModel):
    item: str
    quantity_required: int = Field(..., ge=1, description="Quantity must be at least 1")
    remarks: Optional[str] = None

class JobCardPartCreate(JobCardPartBase):
    pass

class JobCardPart(JobCardPartBase):
    id: UUID
    job_card_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Attachment Schemas ---
class JobCardAttachmentBase(BaseModel):
    file_path: str
    file_name: str
    attachment_type: str # Before Image, After Image, Video, Document

class JobCardAttachment(JobCardAttachmentBase):
    id: UUID
    job_card_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Timeline Schemas ---
class JobCardTimelineBase(BaseModel):
    event_name: str
    notes: Optional[str] = None

class JobCardTimeline(JobCardTimelineBase):
    id: UUID
    job_card_id: UUID
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Sub-schemas for populated Details ---
class CustomerDetails(BaseModel):
    id: UUID
    name: str
    phone: str
    village: str
    taluka: str
    district: str
    latitude: float
    longitude: float

    model_config = ConfigDict(from_attributes=True)

class TractorDetails(BaseModel):
    id: UUID
    model: str
    registration_number: str
    engine_number: str
    chassis_number: str
    warranty_status: str
    current_hours: int
    last_service_date: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)

# --- Inspection Updates ---
class JobCardInspectionUpdate(BaseModel):
    observed_problem: str
    diagnosis: str
    estimated_repair_time: int = Field(..., ge=1, description="Estimated repair time in hours")
    service_type: str # On Site, Workshop
    inspection_notes: Optional[str] = None

# --- Basic updates (Customer Complaint / Notes / Completion) ---
class JobCardUpdate(BaseModel):
    complaint: Optional[str] = None # Support updated complaints listing
    additional_complaint_notes: Optional[str] = None
    work_performed: Optional[str] = None
    mechanic_remarks: Optional[str] = None
    service_summary: Optional[str] = None

# --- Status Updates ---
class JobCardStatusUpdate(BaseModel):
    status: str

# --- Detailed Job Card Response Schema ---
class JobCardBase(BaseModel):
    service_request_id: UUID
    customer_id: UUID
    mechanic_id: UUID
    branch_id: UUID
    tractor_id: UUID
    complaint: str
    additional_complaint_notes: Optional[str] = None
    priority: str
    status: str

class JobCardCreate(JobCardBase):
    pass

class JobCard(JobCardBase):
    id: UUID
    job_card_number: str
    created_at: datetime
    assigned_at: datetime
    completed_at: Optional[datetime] = None

    # Inspection details
    observed_problem: Optional[str] = None
    diagnosis: Optional[str] = None
    estimated_repair_time: Optional[int] = None
    service_type: Optional[str] = None
    inspection_notes: Optional[str] = None

    # Completion details
    work_performed: Optional[str] = None
    mechanic_remarks: Optional[str] = None
    service_summary: Optional[str] = None

    # Automatically populated details via relationships
    customer: Optional[CustomerDetails] = None
    tractor: Optional[TractorDetails] = None

    # Sub-lists
    parts: List[JobCardPart] = []
    timeline: List[JobCardTimeline] = []
    attachments: List[JobCardAttachment] = []

    model_config = ConfigDict(from_attributes=True)
