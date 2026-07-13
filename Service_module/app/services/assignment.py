import logging
from datetime import datetime
from uuid import UUID
from sqlalchemy.orm import Session

from app.models.service_request import ServiceRequest
from app.models.job_card import JobCard
from app.models.notification import Notification
from app.repositories.customer import customer_repo
from app.repositories.branch import branch_repo
from app.repositories.mechanic import mechanic_repo
from app.repositories.job_card import job_card_repo
from app.utils.distance import calculate_haversine_distance

logger = logging.getLogger(__name__)

class AssignmentEngine:
    # Configurable weights for assignment scoring
    # Distance penalty: 1.0 point per kilometer
    # Workload penalty: 5.0 points per active job
    DISTANCE_WEIGHT = 1.0
    WORKLOAD_WEIGHT = 5.0

    @classmethod
    def assign_mechanic_for_request(cls, db: Session, service_request: ServiceRequest) -> JobCard | None:
        """
        Executes the assignment workflow for a service request:
        1. Identify Customer and location.
        2. Determine responsible (nearest) branch.
        3. Fetch and filter available mechanics from that branch.
        4. Calculate distances & workloads.
        5. Score and choose the best mechanic.
        6. Create Job Card and notify the mechanic.
        """
        # 1. Identify Customer and Location
        customer = customer_repo.get(db, id=service_request.customer_id)
        if not customer:
            logger.error(f"Customer {service_request.customer_id} not found for Service Request {service_request.id}")
            return None

        # Resolve location (Service Request location overrides default Customer location)
        req_lat = service_request.customer_latitude
        req_lon = service_request.customer_longitude
        if req_lat is None or req_lon is None:
            req_lat = customer.latitude
            req_lon = customer.longitude
            # Update request with resolved location
            service_request.customer_latitude = req_lat
            service_request.customer_longitude = req_lon

        # 2. Determine Responsible (Nearest) Branch
        branches = branch_repo.get_multi(db)
        if not branches:
            logger.error("No branches configured in the system.")
            return None

        nearest_branch = None
        min_branch_dist = float("inf")

        for branch in branches:
            dist = calculate_haversine_distance(req_lat, req_lon, branch.latitude, branch.longitude)
            if dist < min_branch_dist:
                min_branch_dist = dist
                nearest_branch = branch

        if not nearest_branch:
            logger.error("Failed to determine responsible branch.")
            return None

        # 3. Fetch mechanics from this branch who are Available and under workload capacity
        available_mechanics = mechanic_repo.get_available_by_branch(db, branch_id=nearest_branch.id)
        if not available_mechanics:
            logger.warning(f"No available mechanics found at branch {nearest_branch.name} ({nearest_branch.id})")
            return None

        # 4 & 5. Calculate scores for each candidate mechanic
        best_mechanic = None
        best_score = float("inf")
        selected_distance = 0.0

        for mechanic in available_mechanics:
            # Calculate distance from mechanic's current location to the request location
            distance = calculate_haversine_distance(
                req_lat, req_lon, 
                mechanic.current_latitude, mechanic.current_longitude
            )
            # Scoring logic (lower is better):
            score = (distance * cls.DISTANCE_WEIGHT) + (mechanic.current_active_jobs * cls.WORKLOAD_WEIGHT)

            logger.info(
                f"Mechanic {mechanic.name}: Distance={distance:.2f}km, "
                f"ActiveJobs={mechanic.current_active_jobs}, Score={score:.2f}"
            )

            if score < best_score:
                best_score = score
                best_mechanic = mechanic
                selected_distance = distance

        if not best_mechanic:
            logger.error("No suitable mechanic selected.")
            return None

        logger.info(
            f"Assigning Service Request {service_request.id} to Mechanic {best_mechanic.name} "
            f"at distance {selected_distance:.2f}km, score {best_score:.2f}"
        )

        # 6. Assign mechanic and create Job Card
        # Update Service Request status & assignment info
        service_request.status = "Assigned"
        service_request.assigned_mechanic_id = best_mechanic.id
        service_request.branch_id = nearest_branch.id

        # Update Mechanic active workload
        best_mechanic.current_active_jobs += 1

        # Create Job Card
        job_card = JobCard(
            service_request_id=service_request.id,
            customer_id=service_request.customer_id,
            mechanic_id=best_mechanic.id,
            branch_id=nearest_branch.id,
            tractor_id=service_request.tractor_id,
            complaint=service_request.complaint,
            priority=service_request.priority,
            status="Assigned"
        )
        db.add(job_card)

        # Create Notification for Mechanic
        notification = Notification(
            mechanic_id=best_mechanic.id,
            title="New Job Assigned",
            message=f"Job Card assigned: {service_request.complaint} for customer {customer.name} (Village: {customer.village})."
        )
        db.add(notification)

        # Flush database changes
        db.add(service_request)
        db.add(best_mechanic)
        db.commit()
        db.refresh(job_card)

        return job_card
