from sqlalchemy.orm import Session
from app.models.case import RegistrationCase
from app.models.registration import RegistrationDetails
from app.registration.timeline.timeline import log_timeline_event
from app.registration.documents.docs import update_case_overall_status

def update_case_registration(
    db: Session,
    case: RegistrationCase,
    update_data: dict,
    username: str
) -> RegistrationDetails:
    reg = case.registration_details
    if not reg:
        reg = RegistrationDetails(case_id=case.id)
        db.add(reg)
        db.flush()
        
    # Check if this action triggers a timeline status change
    old_status = reg.status
    
    # Update fields
    for field in ("application_number", "registration_number", "registration_date", "status", "remarks"):
        if field in update_data and update_data[field] is not None:
            setattr(reg, field, update_data[field])
            
    # Auto-status resolution
    if reg.registration_number:
        reg.status = "Generated"
    elif reg.application_number and reg.status == "Draft":
        reg.status = "Submitted"
        
    db.commit()
    
    # Log timeline event
    if reg.status != old_status or reg.status == "Submitted" or reg.status == "Generated":
        event_name = "Registration Submitted" if reg.status == "Submitted" else "RC Generated"
        desc = f"Application Number: {reg.application_number}"
        if reg.status == "Generated":
            desc = f"Registration Number: {reg.registration_number}, Date: {reg.registration_date}"
            
        log_timeline_event(
            db,
            case_id=case.id,
            event_name=event_name,
            description=desc,
            username=username
        )
        
    # Update case status
    update_case_overall_status(db, case)
    db.commit()
    db.refresh(reg)
    
    return reg
