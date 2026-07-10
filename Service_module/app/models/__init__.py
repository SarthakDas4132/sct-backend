from app.models.base import Base
from app.models.branch import Branch
from app.models.mechanic import Mechanic
from app.models.customer import Customer
from app.models.tractor import Tractor
from app.models.service_request import ServiceRequest
from app.models.job_card import JobCard
from app.models.notification import Notification
from app.models.job_card_part import JobCardPart
from app.models.job_card_attachment import JobCardAttachment
from app.models.job_card_timeline import JobCardTimeline

# Import Phase 3 models to register them on the metadata
from app.material_issue.models.spare_part import SparePart
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem

# Import Phase 4 models to register them on the metadata
from app.service.media.models.job_media import JobMedia
from app.service.invoice.models.invoice import Invoice
from app.service.feedback.models.feedback import CustomerFeedback

__all__ = [
    "Base",
    "Branch",
    "Mechanic",
    "Customer",
    "Tractor",
    "ServiceRequest",
    "JobCard",
    "Notification",
    "JobCardPart",
    "JobCardAttachment",
    "JobCardTimeline",
    "SparePart",
    "MaterialIssueSlip",
    "MaterialIssueItem",
    "JobMedia",
    "Invoice",
    "CustomerFeedback",
]
