from app.repositories.branch import branch_repo
from app.repositories.mechanic import mechanic_repo
from app.repositories.customer import customer_repo
from app.repositories.tractor import tractor_repo
from app.repositories.service_request import service_request_repo
from app.repositories.job_card import (
    job_card_repo,
    job_card_part_repo,
    job_card_attachment_repo,
    job_card_timeline_repo,
)

__all__ = [
    "branch_repo",
    "mechanic_repo",
    "customer_repo",
    "tractor_repo",
    "service_request_repo",
    "job_card_repo",
    "job_card_part_repo",
    "job_card_attachment_repo",
    "job_card_timeline_repo",
]
