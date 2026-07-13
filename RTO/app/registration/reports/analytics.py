from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from app.models.case import RegistrationCase
from app.models.document import CustomerDocument, VehicleDocument

def get_dashboard_stats(db: Session, branch_filter: str | None = None) -> dict:
    query = db.query(RegistrationCase)
    if branch_filter:
        query = query.filter(RegistrationCase.branch == branch_filter)
        
    cases = query.all()
    
    stats = {
        "pending_documents": 0,
        "pending_verification": 0,
        "ready_for_registration": 0,
        "registration_submitted": 0,
        "insurance_pending": 0,
        "completed_cases": 0
    }
    
    for c in cases:
        status = c.status
        if status == "Pending Documents":
            stats["pending_documents"] += 1
        elif status == "Pending Verification":
            stats["pending_verification"] += 1
        elif status == "Ready for Registration":
            stats["ready_for_registration"] += 1
        elif status == "Registration Submitted":
            stats["registration_submitted"] += 1
        elif status == "Insurance Pending":
            stats["insurance_pending"] += 1
        elif status == "Completed":
            stats["completed_cases"] += 1
            
    return stats

def get_reports_data(db: Session) -> dict:
    branches = ["Junnar", "Ambegaon", "Parner"]
    branch_summary = []
    
    for branch in branches:
        total_cases = db.query(RegistrationCase).filter(RegistrationCase.branch == branch).count()
        completed_cases = db.query(RegistrationCase).filter(
            RegistrationCase.branch == branch, 
            RegistrationCase.status == "Completed"
        ).count()
        pending_verification = db.query(RegistrationCase).filter(
            RegistrationCase.branch == branch, 
            RegistrationCase.status == "Pending Verification"
        ).count()
        
        # Rejected documents count in this branch
        rejected_cust = db.query(CustomerDocument).join(RegistrationCase).filter(
            RegistrationCase.branch == branch,
            CustomerDocument.status == "Rejected"
        ).count()
        rejected_veh = db.query(VehicleDocument).join(RegistrationCase).filter(
            RegistrationCase.branch == branch,
            VehicleDocument.status == "Rejected"
        ).count()
        
        branch_summary.append({
            "branch": branch,
            "total_cases": total_cases,
            "completed_cases": completed_cases,
            "pending_verification": pending_verification,
            "rejected_documents": rejected_cust + rejected_veh
        })
        
    pending_documents_count = db.query(RegistrationCase).filter(RegistrationCase.status == "Pending Documents").count()
    insurance_pending_count = db.query(RegistrationCase).filter(RegistrationCase.status == "Insurance Pending").count()
    
    # Rejected documents overall count
    rejected_cases_count = db.query(RegistrationCase).filter(
        (RegistrationCase.customer_documents.any(CustomerDocument.status == "Rejected")) |
        (RegistrationCase.vehicle_documents.any(VehicleDocument.status == "Rejected"))
    ).count()
    
    # Dialect check to support both PostgreSQL (to_char) and SQLite (strftime)
    is_sqlite = db.bind.dialect.name == "sqlite"
    
    if is_sqlite:
        daily_date = func.strftime("%Y-%m-%d", RegistrationCase.created_at)
        monthly_date = func.strftime("%Y-%m", RegistrationCase.created_at)
    else:
        daily_date = func.to_char(RegistrationCase.created_at, "YYYY-MM-DD")
        monthly_date = func.to_char(RegistrationCase.created_at, "YYYY-MM")

    # Daily case trends
    daily_query = db.query(
        daily_date.label("date"),
        func.count(RegistrationCase.id).label("count")
    ).group_by("date").order_by("date").all()
    
    daily_trends = [{"date": r.date or "Unknown", "count": r.count} for r in daily_query]
    
    # Monthly case trends
    monthly_query = db.query(
        monthly_date.label("month"),
        func.count(RegistrationCase.id).label("count")
    ).group_by("month").order_by("month").all()
    
    monthly_trends = [{"month": r.month or "Unknown", "count": r.count} for r in monthly_query]
    
    return {
        "branch_summary": branch_summary,
        "pending_documents_count": pending_documents_count,
        "rejected_documents_count": rejected_cases_count,
        "insurance_pending_count": insurance_pending_count,
        "daily_trends": daily_trends,
        "monthly_trends": monthly_trends
    }
