from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class JobCardStart(BaseModel):
    pass

class JobCardComplete(BaseModel):
    work_performed: str = Field(..., min_length=5)
    mechanic_remarks: str = Field(..., min_length=5)
    service_summary: str = Field(..., min_length=5)
    actual_service_duration: Optional[float] = Field(None, description="Actual service duration in hours. Calculated from start time if null.", gt=0.0)
