from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

class CustomerDetailsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    party_type: str
    name: str
    mobile: str
    email: Optional[str] = None

class TractorDetailsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    registration_number: Optional[str] = None
    model: str
    invoice_number: Optional[str] = None

class CaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    branch: str
    case_type: str
    status: str
    created_at: datetime
    customer_name: str # Helper field: customer/buyer name
    document_status: str # Summary of document status (e.g. "Pending Documents", "Verified")
    registration_status: str
    insurance_status: str

class DocumentChecklistItem(BaseModel):
    document_type: str
    category: str # CUSTOMER, VEHICLE, FINANCE, OTHER
    party_type: Optional[str] = None
    status: str # Pending, Uploaded, Verified, Rejected, Missing
    file_path: Optional[str] = None
    remarks: Optional[str] = None

class TimelineEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    event_name: str
    description: Optional[str] = None
    created_by_user: Optional[str] = None
    created_at: datetime

class RemarkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    content: str
    created_by_user: str
    created_at: datetime

class CaseDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    branch: str
    case_type: str
    status: str
    created_at: datetime
    updated_at: datetime
    
    customer_parties: List[CustomerDetailsResponse]
    tractor_details: Optional[TractorDetailsResponse] = None
    document_checklist: List[DocumentChecklistItem]
    timeline_events: List[TimelineEventResponse]
    remarks: List[RemarkResponse]

class CaseCreate(BaseModel):
    case_type: str # NEW or TRANSFER
    branch: Optional[str] = None # Defaults to user's branch
    
    # For NEW
    customer_name: Optional[str] = None
    customer_mobile: Optional[str] = None
    customer_email: Optional[str] = None
    
    # For TRANSFER
    buyer_name: Optional[str] = None
    buyer_mobile: Optional[str] = None
    buyer_email: Optional[str] = None
    seller_name: Optional[str] = None
    seller_mobile: Optional[str] = None
    seller_email: Optional[str] = None
    
    registration_number: Optional[str] = None
    model: str
    invoice_number: Optional[str] = None
