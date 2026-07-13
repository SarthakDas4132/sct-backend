import uuid
from datetime import datetime, date
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.api.deps import get_db, get_current_user, check_case_access, require_role
from app.models.user import User
from app.models.case import RegistrationCase, CustomerDetails, TractorDetails
from app.models.document import CustomerDocument, VehicleDocument
from app.models.remark import CaseRemark
from app.schemas.case import CaseCreate, CaseResponse, CaseDetailResponse, RemarkResponse
from app.schemas.remark import RemarkCreate
from app.registration.customer_kyc.kyc import create_kyc_parties_and_docs
from app.registration.documents.docs import get_required_document_checklist
from app.registration.timeline.timeline import log_timeline_event
from app.core.exceptions import ValidationError, NotFoundError, AccessDeniedError

router = APIRouter()

@router.post("/", response_model=CaseDetailResponse, status_code=status.HTTP_201_CREATED, summary="Create Registration Case")
def create_case(
    case_in: CaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Branch RTO Executive", "Main Branch RTO Manager", "Super Admin"]))
):
    # Determine branch
    branch = case_in.branch
    if current_user.role == "Branch RTO Executive":
        if branch and branch != current_user.branch:
            raise AccessDeniedError(f"Executive from branch '{current_user.branch}' cannot create a case for branch '{branch}'.")
        branch = current_user.branch
    elif not branch:
        raise ValidationError("branch is required for Managers and Admins to create a case.")
        
    if branch not in ("Junnar", "Ambegaon", "Parner"):
        raise ValidationError(f"Invalid branch '{branch}'. Allowed branches: Junnar, Ambegaon, Parner.")
        
    # Generate unique case ID
    case_id = f"CASE-{datetime.utcnow().strftime('%y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
    
    # Create RegistrationCase
    db_case = RegistrationCase(
        id=case_id,
        branch=branch,
        case_type=case_in.case_type.upper(),
        status="Pending Documents"
    )
    db.add(db_case)
    db.flush() # Populate ID
    
    # Create customer parties and documents
    party_data = {}
    if case_in.case_type.upper() == "NEW":
        party_data = {
            "customer_name": case_in.customer_name,
            "customer_mobile": case_in.customer_mobile,
            "customer_email": case_in.customer_email
        }
    else:
        party_data = {
            "buyer_name": case_in.buyer_name,
            "buyer_mobile": case_in.buyer_mobile,
            "buyer_email": case_in.buyer_email,
            "seller_name": case_in.seller_name,
            "seller_mobile": case_in.seller_mobile,
            "seller_email": case_in.seller_email
        }
        
    create_kyc_parties_and_docs(db, case_id=case_id, case_type=case_in.case_type, party_data=party_data)
    
    # Create TractorDetails
    db_tractor = TractorDetails(
        case_id=case_id,
        registration_number=case_in.registration_number,
        model=case_in.model,
        invoice_number=case_in.invoice_number
    )
    db.add(db_tractor)
    
    # Log timeline event
    log_timeline_event(
        db,
        case_id=case_id,
        event_name="Booking Created",
        description=f"Registration Case '{case_id}' created for {case_in.case_type} tractor registration.",
        username=current_user.username
    )
    
    db.commit()
    db.refresh(db_case)
    
    # Append checklist dynamically for response schema mapping
    db_case.document_checklist = get_required_document_checklist(db_case)
    return db_case

@router.get("/", response_model=List[CaseResponse], summary="List and Search Cases")
def list_cases(
    search: Optional[str] = Query(None, description="Search by Customer Name, Mobile, Registration, Engine, Chassis, Case ID"),
    branch: Optional[str] = Query(None, description="Filter by Branch"),
    case_type: Optional[str] = Query(None, description="Filter by Case Type"),
    status: Optional[str] = Query(None, description="Filter by Overall Status"),
    insurance_status: Optional[str] = Query(None, description="Filter by Insurance Status"),
    registration_status: Optional[str] = Query(None, description="Filter by Registration Status"),
    date_start: Optional[date] = Query(None, description="Start Date"),
    date_end: Optional[date] = Query(None, description="End Date"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(RegistrationCase)
    
    # Branch Scoping logic
    if current_user.role == "Branch RTO Executive":
        if branch and branch != current_user.branch:
            raise AccessDeniedError(f"Executive from branch '{current_user.branch}' cannot view cases from branch '{branch}'.")
        query = query.filter(RegistrationCase.branch == current_user.branch)
    elif branch:
        query = query.filter(RegistrationCase.branch == branch)
        
    # Filters
    if case_type:
        query = query.filter(RegistrationCase.case_type == case_type.upper())
    if status:
        query = query.filter(RegistrationCase.status == status)
    if insurance_status:
        doc_status = "Verified" if insurance_status == "Active" else insurance_status
        query = query.filter(RegistrationCase.vehicle_documents.any(
            and_(VehicleDocument.document_type == "Insurance", VehicleDocument.status == doc_status)
        ))
    if registration_status:
        doc_status = "Verified" if registration_status == "Generated" else registration_status
        query = query.filter(RegistrationCase.vehicle_documents.any(
            and_(VehicleDocument.document_type == "RC", VehicleDocument.status == doc_status)
        ))
    if date_start:
        query = query.filter(RegistrationCase.created_at >= datetime.combine(date_start, datetime.min.time()))
    if date_end:
        query = query.filter(RegistrationCase.created_at <= datetime.combine(date_end, datetime.max.time()))
        
    # Search Query
    if search:
        search_term = f"%{search}%"
        query = query.outerjoin(RegistrationCase.customer_parties).outerjoin(RegistrationCase.tractor_details).filter(
            or_(
                RegistrationCase.id.ilike(search_term),
                CustomerDetails.name.ilike(search_term),
                CustomerDetails.mobile.ilike(search_term),
                TractorDetails.registration_number.ilike(search_term),
                TractorDetails.model.ilike(search_term)
            )
        )
        
    cases = query.distinct().all()
    
    response_list = []
    for c in cases:
        # Determine customer name (Buyer name for TRANSFER, Customer name for NEW)
        parties = c.customer_parties
        customer_name = "Unknown"
        if c.case_type == "NEW":
            cust_party = next((p for p in parties if p.party_type == "CUSTOMER"), None)
            if cust_party:
                customer_name = cust_party.name
        else:
            buyer_party = next((p for p in parties if p.party_type == "BUYER"), None)
            if buyer_party:
                customer_name = buyer_party.name
                
        # Resolve document status summary
        doc_statuses = [doc.status for doc in c.customer_documents] + [doc.status for doc in c.vehicle_documents]
        doc_status = "Pending"
        if all(s == "Verified" for s in doc_statuses):
            doc_status = "Verified"
        elif any(s == "Rejected" for s in doc_statuses):
            doc_status = "Rejected"
        elif all(s in ("Uploaded", "Verified") for s in doc_statuses):
            doc_status = "Uploaded"
            
        # Resolve RTO registration document status
        rc_doc = next((doc for doc in c.vehicle_documents if doc.document_type == "RC"), None)
        reg_status = rc_doc.status if rc_doc else "Pending"
        if reg_status == "Verified":
            reg_status = "Generated"

        # Resolve Insurance document status
        ins_doc = next((doc for doc in c.vehicle_documents if doc.document_type == "Insurance"), None)
        ins_status = ins_doc.status if ins_doc else "Pending"
        if ins_status == "Verified":
            ins_status = "Active"
        
        response_list.append({
            "id": c.id,
            "branch": c.branch,
            "case_type": c.case_type,
            "status": c.status,
            "created_at": c.created_at,
            "customer_name": customer_name,
            "document_status": doc_status,
            "registration_status": reg_status,
            "insurance_status": ins_status
        })
        
    return response_list

@router.get("/{case_id}", response_model=CaseDetailResponse, summary="Get Case Details")
def get_case_details(
    case_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(RegistrationCase).filter(RegistrationCase.id == case_id).first()
    if not case:
        raise NotFoundError(f"Registration case '{case_id}' not found.")
        
    check_case_access(current_user, case)
    
    # Attach checklist dynamically
    case.document_checklist = get_required_document_checklist(case)
    return case

@router.post("/{case_id}/remarks", response_model=RemarkResponse, summary="Add Remark to Case")
def add_case_remark(
    case_id: str,
    remark_in: RemarkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    case = db.query(RegistrationCase).filter(RegistrationCase.id == case_id).first()
    if not case:
        raise NotFoundError(f"Registration case '{case_id}' not found.")
        
    check_case_access(current_user, case)
    
    remark = CaseRemark(
        case_id=case_id,
        content=remark_in.content,
        created_by_user=current_user.username
    )
    db.add(remark)
    
    # Log timeline event
    log_timeline_event(
        db,
        case_id=case_id,
        event_name="Remark Added",
        description=f"New remark: {remark_in.content[:100]}",
        username=current_user.username
    )
    
    db.commit()
    db.refresh(remark)
    return remark
