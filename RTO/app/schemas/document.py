from typing import Optional
from pydantic import BaseModel

class DocumentUploadResponse(BaseModel):
    case_id: str
    document_category: str # CUSTOMER, VEHICLE, FINANCE, OTHER
    document_type: str
    status: str
    file_path: str

class DocumentVerifyRequest(BaseModel):
    document_category: str # CUSTOMER, VEHICLE, FINANCE, OTHER
    document_type: str
    party_type: Optional[str] = None # For customer documents
    status: str # Verified, Rejected
    remarks: Optional[str] = None # Reason if rejected
