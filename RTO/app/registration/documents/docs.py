from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.case import RegistrationCase
from app.models.document import CustomerDocument, VehicleDocument
from app.registration.document_provider.provider import provider_registry
from app.registration.timeline.timeline import log_timeline_event
from app.core.exceptions import ValidationError, NotFoundError

def get_required_document_checklist(case: RegistrationCase) -> list:
    checklist = []
    
    # Customer documents
    for doc in case.customer_documents:
        checklist.append({
            "document_type": doc.document_type,
            "category": "CUSTOMER",
            "party_type": doc.party_type,
            "status": doc.status,
            "file_path": doc.file_path,
            "remarks": doc.remarks
        })
        
    # Vehicle documents
    for doc in case.vehicle_documents:
        checklist.append({
            "document_type": doc.document_type,
            "category": "VEHICLE",
            "party_type": None,
            "status": doc.status,
            "file_path": doc.file_path,
            "remarks": doc.remarks
        })
        
    return checklist

def update_case_overall_status(db: Session, case: RegistrationCase) -> None:
    # Gather statuses
    pre_reg_statuses = [doc.status for doc in case.customer_documents] + [
        doc.status for doc in case.vehicle_documents if doc.document_type not in ("RC", "Insurance")
    ]
    post_reg_statuses = [
        doc.status for doc in case.vehicle_documents if doc.document_type in ("RC", "Insurance")
    ]
    
    # If the case is already Completed, do not revert status based on documents
    if case.status == "Completed":
        return
        
    # Check pre-registration documents
    if any(s == "Rejected" for s in pre_reg_statuses):
        case.status = "Pending Documents" # Needs re-upload of pre-reg docs
        return
        
    if any(s in ("Pending", "Missing") for s in pre_reg_statuses):
        case.status = "Pending Documents"
        return
        
    if not all(s == "Verified" for s in pre_reg_statuses):
        case.status = "Pending Verification"
        return
        
    # At this point, pre-registration docs are fully Verified!
    # Now check post-registration documents (RC and Insurance)
    if all(s == "Verified" for s in post_reg_statuses):
        case.status = "Completed"
        log_timeline_event(db, case.id, "Case Closed", "Registration Case completed successfully with all documents verified.")
        return
        
    if any(s == "Rejected" for s in post_reg_statuses):
        case.status = "Pending Documents"
        return
        
    if any(s == "Uploaded" for s in post_reg_statuses):
        case.status = "Pending Verification"
        return

    # If the post-reg docs are still Pending/Missing, the case is Ready for Registration!
    case.status = "Ready for Registration"

def upload_case_document(
    db: Session, 
    case: RegistrationCase, 
    category: str, 
    document_type: str, 
    party_type: str | None, 
    file_content: bytes, 
    file_name: str, 
    provider_name: str = "manual", 
    username: str = None
) -> str:
    category_upper = category.upper()
    
    # 1. Store via provider
    provider = provider_registry.get(provider_name)
    stored_path = provider.upload_document(
        case_id=case.id,
        document_category=category_upper,
        document_type=document_type,
        file_content=file_content,
        file_name=file_name
    )
    
    # 2. Update DB record
    if category_upper == "CUSTOMER":
        if not party_type:
            raise ValidationError("party_type is required for Customer documents.")
            
        doc = db.query(CustomerDocument).filter(
            CustomerDocument.case_id == case.id,
            CustomerDocument.party_type == party_type,
            CustomerDocument.document_type == document_type
        ).first()
        
        if not doc:
            # Dynamically create if not pre-initialized (supporting extra docs)
            doc = CustomerDocument(
                case_id=case.id,
                party_type=party_type,
                document_type=document_type
            )
            db.add(doc)
            
        doc.file_path = stored_path
        doc.status = "Uploaded"
        doc.remarks = None
        
    elif category_upper == "VEHICLE":
        doc = db.query(VehicleDocument).filter(
            VehicleDocument.case_id == case.id,
            VehicleDocument.document_type == document_type
        ).first()
        
        if not doc:
            doc = VehicleDocument(
                case_id=case.id,
                document_type=document_type
            )
            db.add(doc)
            
        doc.file_path = stored_path
        doc.status = "Uploaded"
        doc.remarks = None
    else:
        raise ValidationError(f"Document category '{category}' is not supported for upload.")
        
    db.commit()
    
    # 3. Log event
    party_str = f" for {party_type}" if party_type else ""
    log_timeline_event(
        db, 
        case_id=case.id, 
        event_name="Documents Uploaded", 
        description=f"Uploaded document '{document_type}'{party_str}.",
        username=username
    )
    
    # 4. Update case status
    update_case_overall_status(db, case)
    db.commit()
    
    return stored_path
