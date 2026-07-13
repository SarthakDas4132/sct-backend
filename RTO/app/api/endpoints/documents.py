from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query, status
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user, check_case_access, require_role
from app.models.user import User
from app.models.case import RegistrationCase
from app.schemas.document import DocumentUploadResponse, DocumentVerifyRequest
from app.registration.documents.docs import upload_case_document
from app.registration.verification.verify import verify_or_reject_document
from app.core.exceptions import ValidationError, NotFoundError

router = APIRouter()

@router.post("/{case_id}/upload", response_model=DocumentUploadResponse, summary="Upload Case Document")
async def upload_document(
    case_id: str,
    category: str = Form(..., description="Document category (CUSTOMER or VEHICLE)"),
    document_type: str = Form(..., description="Document type (Aadhaar, PAN, Address Proof, Photo, Signature, Invoice, RC, etc.)"),
    party_type: Optional[str] = Form(None, description="Party type (CUSTOMER, BUYER, SELLER) - required for CUSTOMER documents"),
    provider: str = Form("manual", description="Document provider registry name (manual, digilocker)"),
    file: UploadFile = File(..., description="The document file to upload"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(RegistrationCase).filter(RegistrationCase.id == case_id).first()
    if not case:
        raise NotFoundError(f"Registration case '{case_id}' not found.")
        
    check_case_access(current_user, case)
    
    # Validation
    category_upper = category.upper()
    if category_upper == "CUSTOMER" and not party_type:
        raise ValidationError("party_type is required for CUSTOMER documents.")
        
    file_bytes = await file.read()
    
    stored_path = upload_case_document(
        db=db,
        case=case,
        category=category_upper,
        document_type=document_type,
        party_type=party_type,
        file_content=file_bytes,
        file_name=file.filename,
        provider_name=provider,
        username=current_user.username
    )
    
    return {
        "case_id": case_id,
        "document_category": category_upper,
        "document_type": document_type,
        "status": "Uploaded",
        "file_path": stored_path
    }

@router.post("/{case_id}/verify", summary="Verify or Reject Document")
def verify_document(
    case_id: str,
    verify_in: DocumentVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Branch RTO Executive", "Main Branch RTO Manager", "Super Admin"]))
):
    case = db.query(RegistrationCase).filter(RegistrationCase.id == case_id).first()
    if not case:
        raise NotFoundError(f"Registration case '{case_id}' not found.")
        
    check_case_access(current_user, case)
    
    verification = verify_or_reject_document(
        db=db,
        case=case,
        category=verify_in.document_category,
        document_type=verify_in.document_type,
        party_type=verify_in.party_type,
        status=verify_in.status,
        remarks=verify_in.remarks,
        username=current_user.username
    )
    
    return {
        "id": verification.id,
        "case_id": case_id,
        "document_type": verify_in.document_type,
        "status": verification.status,
        "remarks": verification.remarks,
        "verified_by_user": verification.verified_by_user,
        "verified_at": verification.created_at
    }
