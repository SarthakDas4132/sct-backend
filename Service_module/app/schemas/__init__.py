from app.schemas.branch import Branch, BranchCreate
from app.schemas.mechanic import Mechanic, MechanicCreate, MechanicUpdate
from app.schemas.customer import Customer, CustomerCreate
from app.schemas.tractor import Tractor, TractorCreate
from app.schemas.service_request import ServiceRequest, ServiceRequestCreate, ServiceRequestStatusUpdate
from app.schemas.job_card import JobCard, JobCardCreate, JobCardStatusUpdate
from app.schemas.notification import Notification, NotificationCreate

__all__ = [
    "Branch",
    "BranchCreate",
    "Mechanic",
    "MechanicCreate",
    "MechanicUpdate",
    "Customer",
    "CustomerCreate",
    "Tractor",
    "TractorCreate",
    "ServiceRequest",
    "ServiceRequestCreate",
    "ServiceRequestStatusUpdate",
    "JobCard",
    "JobCardCreate",
    "JobCardStatusUpdate",
    "Notification",
    "NotificationCreate",
]
