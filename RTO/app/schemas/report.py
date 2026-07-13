from typing import List, Dict, Any
from pydantic import BaseModel

class DashboardStatsResponse(BaseModel):
    pending_documents: int
    pending_verification: int
    ready_for_registration: int
    registration_submitted: int
    insurance_pending: int
    completed_cases: int

class ReportBranchSummaryResponse(BaseModel):
    branch: str
    total_cases: int
    completed_cases: int
    pending_verification: int
    rejected_documents: int

class DailyCaseTrendResponse(BaseModel):
    date: str
    count: int

class MonthlyCaseTrendResponse(BaseModel):
    month: str
    count: int

class ReportsResponse(BaseModel):
    branch_summary: List[ReportBranchSummaryResponse]
    pending_documents_count: int
    rejected_documents_count: int
    insurance_pending_count: int
    daily_trends: List[DailyCaseTrendResponse]
    monthly_trends: List[MonthlyCaseTrendResponse]
