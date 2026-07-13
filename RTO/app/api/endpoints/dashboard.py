from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user, require_role
from app.models.user import User
from app.schemas.report import DashboardStatsResponse, ReportsResponse
from app.registration.reports.analytics import get_dashboard_stats, get_reports_data
from app.core.exceptions import AccessDeniedError

router = APIRouter()

@router.get("/stats", response_model=DashboardStatsResponse, summary="Get Dashboard KPI Stats")
def get_stats(
    branch: Optional[str] = Query(None, description="Branch filter for Managers/Admins"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    branch_filter = branch
    if current_user.role == "Branch RTO Executive":
        if branch and branch != current_user.branch:
            raise AccessDeniedError("Executives can only view dashboard stats for their assigned branch.")
        branch_filter = current_user.branch
        
    stats = get_dashboard_stats(db, branch_filter=branch_filter)
    return stats

@router.get("/reports", response_model=ReportsResponse, summary="Get Analytical Reports (Manager & Admin only)")
def get_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["Main Branch RTO Manager", "Super Admin"]))
):
    data = get_reports_data(db)
    return data
