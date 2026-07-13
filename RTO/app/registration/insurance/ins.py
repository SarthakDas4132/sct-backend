from sqlalchemy.orm import Session
from app.models.case import RegistrationCase
from app.models.insurance import InsuranceDetails
from app.registration.timeline.timeline import log_timeline_event
from app.registration.documents.docs import update_case_overall_status

def update_case_insurance(
    db: Session,
    case: RegistrationCase,
    update_data: dict,
    username: str
) -> InsuranceDetails:
    ins = case.insurance_details
    if not ins:
        ins = InsuranceDetails(case_id=case.id)
        db.add(ins)
        db.flush()
        
    old_status = ins.status
    
    # Update fields
    for field in ("provider", "policy_number", "start_date", "expiry_date", "status"):
        if field in update_data and update_data[field] is not None:
            setattr(ins, field, update_data[field])
            
    # Auto-resolve status
    if ins.policy_number and ins.status == "Pending":
        ins.status = "Active"
        
    db.commit()
    
    # Log timeline event
    if ins.status != old_status or ins.status == "Active":
        log_timeline_event(
            db,
            case_id=case.id,
            event_name="Insurance Generated",
            description=f"Provider: {ins.provider}, Policy: {ins.policy_number}",
            username=username
        )
        
    # Update case status
    update_case_overall_status(db, case)
    db.commit()
    db.refresh(ins)
    
    return ins
