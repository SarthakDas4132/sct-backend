from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class MechanicBase(BaseModel):
    employee_code: str
    name: str
    phone_number: str
    branch_id: UUID
    experience: int
    current_status: str = "Available" # Available, Busy, Working, On Route, Offline, Leave
    current_latitude: float
    current_longitude: float
    current_active_jobs: int = 0
    maximum_jobs_per_day: int = 3
    skills: str # Comma separated list of skills

class MechanicCreate(MechanicBase):
    pass

class MechanicUpdate(BaseModel):
    current_status: str | None = None
    current_latitude: float | None = None
    current_longitude: float | None = None
    current_active_jobs: int | None = None
    maximum_jobs_per_day: int | None = None

class Mechanic(MechanicBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
