from sqlalchemy.orm import Session
from app.models.case import RegistrationCase
from app.models.document import CustomerDocument, VehicleDocument
from app.models.verification import DocumentVerification
from app.registration.timeline.timeline import log_timeline_event
from app.registration.documents.docs import update_case_overall_status
from app.core.exceptions import ValidationError, NotFoundError

def verify_or_reject_document(
    db: Session,
    case: RegistrationCase,
    category: str,
    document_type: str,
    party_type: str | None,
    status: str, # Verified, Rejected
    remarks: str | None,
    username: str
) -> DocumentVerification:
    status_upper = status.capitalize() # Verified, Rejected
    if status_upper not in ("Verified", "Rejected"):
        raise ValidationError("Verification status must be 'Verified' or 'Rejected'.")
        
    if status_upper == "Rejected" and not remarks:
        raise ValidationError("Remarks are required when rejecting a document.")
        
    category_upper = category.upper()
    
    # Find the document
    if category_upper == "CUSTOMER":
        if not party_type:
            raise ValidationError("party_type is required for Customer documents.")
            
        doc = db.query(CustomerDocument).filter(
            CustomerDocument.case_id == case.id,
            CustomerDocument.party_type == party_type,
            CustomerDocument.document_type == document_type
        ).first()
        
        if not doc:
            raise NotFoundError(f"Customer document '{document_type}' for party '{party_type}' not found.")
            
        doc.status = status_upper
        doc.remarks = remarks if status_upper == "Rejected" else None
        
    elif category_upper == "VEHICLE":
        doc = db.query(VehicleDocument).filter(
            VehicleDocument.case_id == case.id,
            VehicleDocument.document_type == document_type
        ).first()
        
        if not doc:
            raise NotFoundError(f"Vehicle document '{document_type}' not found.")
            
        doc.status = status_upper
        doc.remarks = remarks if status_upper == "Rejected" else None
    else:
        raise ValidationError(f"Document category '{category}' is not supported for verification.")
        
    # Log verification record
    verification = DocumentVerification(
        case_id=case.id,
        document_category=category_upper,
        document_type=document_type,
        status=status_upper,
        verified_by_user=username,
        remarks=remarks
    )
    db.add(verification)
    
    # Log timeline event
    party_str = f" ({party_type})" if party_type else ""
    event_name = f"{document_type} Verified" if status_upper == "Verified" else f"{document_type} Rejected"
    desc_str = f"Document verified by {username}." if status_upper == "Verified" else f"Document rejected: {remarks}"
    
    log_timeline_event(
        db,
        case_id=case.id,
        event_name=event_name,
        description=f"{document_type}{party_str} - {desc_str}",
        username=username
    )
    
    # Update case status
    update_case_overall_status(db, case)
    db.commit()
    db.refresh(verification)
    
    return verification
