from __future__ import annotations

import re
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.exceptions import NotFoundError, ValidationError
from app.models.bill import Bill
from app.models.bill_item import BillItem
from app.models.customer import Customer
from app.models.product import Product
from app.models.service_record import ServiceRecord
from app.models.warranty import CustomerProduct, Warranty, WarrantyClaim, WarrantyDocument
from app.schemas.warranty import (
    CustomerProductCreate,
    CustomerProductRead,
    CustomerProductUpdate,
    WarrantyClaimCreate,
    WarrantyClaimStatusUpdate,
    WarrantyDetailRead,
    WarrantyDocumentRead,
    WarrantyExpiryAlertRead,
    WarrantyRead,
)


class WarrantyService:
    TERMINAL_WARRANTY_STATUSES = {"Claimed", "Suspended", "Cancelled"}
    ACTIVE_WARRANTY_STATUSES = {"Active", "Expired", "Claimed", "Suspended", "Cancelled"}
    CLAIM_STATUSES = {"Pending", "Approved", "Rejected"}

    @staticmethod
    def normalize_warranty_status(status: str | None) -> str:
        if not status:
            return "Active"
        normalized = status.strip()
        mapping = {
            "active": "Active",
            "expired": "Expired",
            "claimed": "Claimed",
            "suspended": "Suspended",
            "cancelled": "Cancelled",
        }
        return mapping.get(normalized.lower(), normalized)

    @staticmethod
    def normalize_claim_status(status: str | None) -> str:
        if not status:
            return "Pending"
        normalized = status.strip()
        mapping = {
            "pending": "Pending",
            "approved": "Approved",
            "rejected": "Rejected",
        }
        return mapping.get(normalized.lower(), normalized)

    @staticmethod
    def _add_months(start_date: date, months: int) -> date:
        year = start_date.year + (start_date.month - 1 + months) // 12
        month = (start_date.month - 1 + months) % 12 + 1
        day = min(start_date.day, [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28, 31, 30,
                                   31, 30, 31, 31, 30, 31, 30, 31][month - 1])
        return date(year, month, day)

    @staticmethod
    def _parse_warranty_months(product: Product) -> int:
        if product.warranty_period:
            match = re.search(r"(\d+)", product.warranty_period)
            if match:
                return max(int(match.group(1)), 1)
        return max(int(settings.default_warranty_months), 1)

    @staticmethod
    def _is_warranty_eligible(product: Product) -> bool:
        category = (product.category or "").lower()
        return "tractor" in category or bool(product.warranty_period)

    @staticmethod
    def _build_warranty_number(db: Session, purchase_date: date) -> str:
        year = purchase_date.year
        prefix = f"WRN-{year}-"
        existing_count = db.execute(
            select(func.count(Warranty.id)).where(Warranty.warranty_number.like(f"{prefix}%"))
        ).scalar_one()
        return f"{prefix}{int(existing_count or 0) + 1:04d}"

    @staticmethod
    def refresh_status(warranty: Warranty, today: date | None = None) -> Warranty:
        today = today or date.today()
        warranty.status = WarrantyService.normalize_warranty_status(warranty.status)
        if warranty.status in WarrantyService.TERMINAL_WARRANTY_STATUSES:
            return warranty
        warranty.status = "Expired" if warranty.expiry_date < today else "Active"
        return warranty

    @staticmethod
    def get_customer_warranties(db: Session, customer_id: int) -> list[Warranty]:
        warranties = list(
            db.execute(
                select(Warranty).where(Warranty.customer_id == customer_id).order_by(Warranty.expiry_date.desc())
            )
            .scalars()
            .all()
        )
        for warranty in warranties:
            WarrantyService.refresh_status(warranty)
        db.commit()
        return warranties

    @staticmethod
    def create_sale_coverage(
        db: Session,
        bill: Bill,
        products_by_id: dict[int, Product],
        bill_item_units: list[tuple[BillItem, list]],
    ) -> list[Warranty]:
        created_warranties: list[Warranty] = []
        bill_date = bill.created_at.date() if isinstance(bill.created_at, datetime) else date.today()
        from app.services.service_record_service import ServiceRecordService

        for bill_item, unit_details in bill_item_units:
            product = products_by_id.get(bill_item.product_id)
            if product is None:
                continue

            unit_details_copy = list(unit_details)
            for _ in range(max(int(bill_item.quantity), 1)):
                unit_detail = unit_details_copy.pop(0) if unit_details_copy else None
                customer_product = CustomerProduct(
                    customer_id=bill.customer_id,
                    product_id=product.id,
                    bill_id=bill.id,
                    bill_item_id=bill_item.id,
                    serial_number=getattr(unit_detail, "serial_number", None),
                    engine_number=getattr(unit_detail, "engine_number", None),
                    chassis_number=getattr(unit_detail, "chassis_number", None),
                    purchase_date=bill_date,
                )
                db.add(customer_product)
                db.flush()

                warranty = None
                if WarrantyService._is_warranty_eligible(product):
                    warranty_months = WarrantyService._parse_warranty_months(product)
                    expiry_date = WarrantyService._add_months(bill_date, warranty_months)
                    warranty = Warranty(
                        warranty_number=WarrantyService._build_warranty_number(db, bill_date),
                        customer_id=bill.customer_id,
                        product_id=product.id,
                        customer_product_id=customer_product.id,
                        bill_id=bill.id,
                        purchase_date=bill_date,
                        expiry_date=expiry_date,
                        status="Active",
                    )
                    db.add(warranty)
                    db.flush()
                    created_warranties.append(warranty)

                ServiceRecordService.create_service_schedules_for_sale(
                    db,
                    customer_product=customer_product,
                    warranty=warranty,
                )

        return created_warranties

    @staticmethod
    def get_warranty(db: Session, warranty_id: int) -> Warranty:
        warranty = db.execute(
            select(Warranty)
            .options(selectinload(Warranty.claims), selectinload(Warranty.documents))
            .where(Warranty.id == warranty_id)
        ).scalar_one_or_none()
        if warranty is None:
            raise NotFoundError("Warranty not found.")
        WarrantyService.refresh_status(warranty)
        db.commit()
        return warranty

    @staticmethod
    def list_warranties(db: Session) -> list[Warranty]:
        warranties = list(db.execute(select(Warranty).order_by(Warranty.created_at.desc())).scalars().all())
        for warranty in warranties:
            WarrantyService.refresh_status(warranty)
        db.commit()
        return warranties

    @staticmethod
    def get_warranty_detail(db: Session, warranty_id: int) -> WarrantyDetailRead:
        warranty = db.execute(
            select(Warranty)
            .options(selectinload(Warranty.claims), selectinload(Warranty.documents))
            .where(Warranty.id == warranty_id)
        ).scalar_one_or_none()
        if warranty is None:
            raise NotFoundError("Warranty not found.")

        WarrantyService.refresh_status(warranty)

        customer = db.get(Customer, warranty.customer_id)
        product = db.get(Product, warranty.product_id)
        if customer is None or product is None:
            raise NotFoundError("Customer or product not found.")

        service_records = list(
            db.execute(
                select(ServiceRecord)
                .where(ServiceRecord.customer_id == warranty.customer_id)
                .where(ServiceRecord.product_id == warranty.product_id)
                .order_by(ServiceRecord.service_date.desc(), ServiceRecord.created_at.desc())
            )
            .scalars()
            .all()
        )
        customer_product = db.execute(
            select(CustomerProduct).where(CustomerProduct.id == warranty.customer_product_id)
        ).scalar_one_or_none()

        db.commit()
        return WarrantyDetailRead(
            **WarrantyRead.model_validate(warranty, from_attributes=True).model_dump(),
            customer_name=customer.name,
            product_name=product.name,
            service_records=service_records,
            claim_history=sorted(warranty.claims, key=lambda claim: claim.created_at, reverse=True),
            documents=sorted(warranty.documents, key=lambda document: document.uploaded_at, reverse=True),
            customer_product=(
                CustomerProductRead.model_validate(customer_product, from_attributes=True)
                if customer_product is not None
                else None
            ),
        )

    @staticmethod
    def list_expiring_warranties(db: Session, days: int = 30) -> list[WarrantyExpiryAlertRead]:
        today = date.today()
        cutoff = today + timedelta(days=days)
        warranties = list(
            db.execute(
                select(Warranty, Customer.name, Product.name)
                .join(Customer, Customer.id == Warranty.customer_id)
                .join(Product, Product.id == Warranty.product_id)
                .where(Warranty.expiry_date >= today)
                .where(Warranty.expiry_date <= cutoff)
                .where(Warranty.status.in_(["Active", "active"]))
                .order_by(Warranty.expiry_date.asc(), Warranty.id.asc())
            ).all()
        )
        alerts = [
            WarrantyExpiryAlertRead(
                warranty_id=warranty.id,
                warranty_number=warranty.warranty_number,
                customer_name=customer_name,
                product_name=product_name,
                expiry_date=warranty.expiry_date,
                days_remaining=(warranty.expiry_date - today).days,
            )
            for warranty, customer_name, product_name in warranties
        ]
        return alerts

    @staticmethod
    def create_warranty_claim(db: Session, warranty_id: int, payload: WarrantyClaimCreate) -> WarrantyClaim:
        warranty = WarrantyService.get_warranty(db, warranty_id)
        claim = WarrantyClaim(
            warranty_id=warranty.id,
            customer_id=warranty.customer_id,
            product_id=warranty.product_id,
            claim_date=date.today(),
            issue_description=payload.issue_description,
            status="Pending",
            remarks=payload.remarks,
        )
        warranty.status = "Claimed"
        db.add(claim)
        db.commit()
        db.refresh(claim)
        return claim

    @staticmethod
    def list_warranty_claims(db: Session, warranty_id: int) -> list[WarrantyClaim]:
        WarrantyService.get_warranty(db, warranty_id)
        return list(
            db.execute(
                select(WarrantyClaim)
                .where(WarrantyClaim.warranty_id == warranty_id)
                .order_by(WarrantyClaim.created_at.desc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def update_warranty_claim_status(
        db: Session, claim_id: int, payload: WarrantyClaimStatusUpdate
    ) -> WarrantyClaim:
        claim = db.get(WarrantyClaim, claim_id)
        if claim is None:
            raise NotFoundError("Warranty claim not found.")

        status = WarrantyService.normalize_claim_status(payload.status)
        if status not in WarrantyService.CLAIM_STATUSES:
            raise ValidationError("Invalid warranty claim status.")

        claim.status = status
        claim.remarks = payload.remarks if payload.remarks is not None else claim.remarks

        warranty = db.get(Warranty, claim.warranty_id)
        if warranty is not None:
            if status == "Approved":
                warranty.status = "Claimed"
            elif status == "Rejected":
                warranty_service_status = "Expired" if warranty.expiry_date < date.today() else "Active"
                warranty.status = warranty_service_status

        db.commit()
        db.refresh(claim)
        return claim

    @staticmethod
    def add_warranty_documents(
        db: Session,
        warranty_id: int,
        files: list[UploadFile],
        document_type: str,
    ) -> list[WarrantyDocument]:
        warranty = WarrantyService.get_warranty(db, warranty_id)
        if not files:
            raise ValidationError("At least one document file is required.")

        upload_root = Path(settings.warranty_document_upload_dir)
        warranty_dir = upload_root / (warranty.warranty_number or f"warranty-{warranty.id}")
        warranty_dir.mkdir(parents=True, exist_ok=True)

        created_documents: list[WarrantyDocument] = []
        for upload in files:
            if not upload.filename:
                raise ValidationError("Uploaded document must include a filename.")
            stored_name = f"{uuid4().hex}{Path(upload.filename).suffix.lower()}"
            destination = warranty_dir / stored_name
            with destination.open("wb") as buffer:
                shutil.copyfileobj(upload.file, buffer)
            document = WarrantyDocument(
                warranty_id=warranty.id,
                file_path=f"/uploads/warranties/{warranty_dir.name}/{stored_name}",
                document_type=document_type,
            )
            db.add(document)
            created_documents.append(document)

        db.commit()
        for document in created_documents:
            db.refresh(document)
        return created_documents

    @staticmethod
    def list_warranty_documents(db: Session, warranty_id: int) -> list[WarrantyDocument]:
        WarrantyService.get_warranty(db, warranty_id)
        return list(
            db.execute(
                select(WarrantyDocument)
                .where(WarrantyDocument.warranty_id == warranty_id)
                .order_by(WarrantyDocument.uploaded_at.desc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def create_customer_product(db: Session, payload: CustomerProductCreate) -> CustomerProduct:
        if db.get(Customer, payload.customer_id) is None:
            raise NotFoundError("Customer not found.")
        if db.get(Product, payload.product_id) is None:
            raise NotFoundError("Product not found.")
        if payload.bill_id is not None and db.get(Bill, payload.bill_id) is None:
            raise NotFoundError("Bill not found.")
        if payload.bill_item_id is not None and db.get(BillItem, payload.bill_item_id) is None:
            raise NotFoundError("Bill item not found.")

        customer_product = CustomerProduct(**payload.model_dump())
        db.add(customer_product)
        db.commit()
        db.refresh(customer_product)
        return customer_product

    @staticmethod
    def update_customer_product(
        db: Session, customer_product_id: int, payload: CustomerProductUpdate
    ) -> CustomerProduct:
        customer_product = db.get(CustomerProduct, customer_product_id)
        if customer_product is None:
            raise NotFoundError("Customer product not found.")
        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(customer_product, field, value)
        db.commit()
        db.refresh(customer_product)
        return customer_product

    @staticmethod
    def list_customer_products(
        db: Session,
        customer_id: int | None = None,
        product_id: int | None = None,
    ) -> list[CustomerProduct]:
        query = select(CustomerProduct)
        if customer_id is not None:
            query = query.where(CustomerProduct.customer_id == customer_id)
        if product_id is not None:
            query = query.where(CustomerProduct.product_id == product_id)
        return list(db.execute(query.order_by(CustomerProduct.purchase_date.desc())).scalars().all())

    @staticmethod
    def get_customer_product(db: Session, customer_product_id: int) -> CustomerProduct:
        customer_product = db.get(CustomerProduct, customer_product_id)
        if customer_product is None:
            raise NotFoundError("Customer product not found.")
        return customer_product
