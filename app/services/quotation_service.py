from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError, ValidationError
from app.models.customer import Customer
from app.models.product import Product
from app.models.quotation import Quotation
from app.models.quotation_item import QuotationItem
from app.schemas.bill import BillCreate, BillItemCreate, QuotationConvertRequest
from app.schemas.quotation import (
    QuotationCreate,
    QuotationItemCreate,
    QuotationItemUpdate,
    QuotationRejectRequest,
    QuotationUpdate,
)
from app.services.billing_service import BillingService


class QuotationService:
    TERMINAL_STATUSES = {"Rejected", "Converted"}

    @staticmethod
    def _get_customer(db: Session, customer_id: int) -> Customer:
        customer = db.get(Customer, customer_id)
        if customer is None:
            raise NotFoundError("Customer not found.")
        return customer

    @staticmethod
    def _get_active_product(db: Session, product_id: int) -> Product:
        product = db.execute(
            select(Product)
            .where(Product.id == product_id)
            .where(Product.is_deleted.is_(False))
            .where(Product.is_active.is_(True))
        ).scalar_one_or_none()
        if product is None:
            raise NotFoundError(f"Product {product_id} not found or inactive.")
        return product

    @staticmethod
    def _build_quotation_number(db: Session) -> str:
        year = datetime.now(timezone.utc).year
        prefix = f"QT-{year}-"
        latest = db.execute(
            select(Quotation.quotation_number)
            .where(Quotation.quotation_number.like(f"{prefix}%"))
            .order_by(Quotation.quotation_number.desc())
            .limit(1)
        ).scalar_one_or_none()

        next_sequence = 1
        if latest:
            try:
                next_sequence = int(latest.rsplit("-", 1)[-1]) + 1
            except ValueError:
                next_sequence = 1
        return f"{prefix}{next_sequence:04d}"

    @staticmethod
    def _load_quotation(db: Session, quotation_id: int) -> Quotation:
        quotation = db.execute(
            select(Quotation)
            .options(selectinload(Quotation.items))
            .where(Quotation.id == quotation_id)
        ).scalar_one_or_none()
        if quotation is None:
            raise NotFoundError("Quotation not found.")
        return quotation

    @staticmethod
    def _replace_items(
        db: Session,
        quotation: Quotation,
        items: list[QuotationItemCreate],
    ) -> None:
        if not items:
            raise ValidationError("Quotation must contain at least one item.")

        quotation.items.clear()
        total_amount = Decimal("0.00")
        for item in items:
            product = QuotationService._get_active_product(db, item.product_id)
            rate = Decimal(str(product.selling_price))
            amount = (rate * item.quantity).quantize(Decimal("0.01"))
            total_amount += amount
            quotation.items.append(
                QuotationItem(
                    product_id=product.id,
                    product_name=product.name,
                    quantity=item.quantity,
                    rate=rate,
                    amount=amount,
                )
            )

        quotation.total_amount = total_amount.quantize(Decimal("0.01"))

    @staticmethod
    def _validate_editable(quotation: Quotation) -> None:
        if quotation.status in QuotationService.TERMINAL_STATUSES:
            raise ValidationError(f"Quotation cannot be modified when status is {quotation.status}.")
        if quotation.converted_bill_id is not None:
            raise ValidationError("Converted quotations cannot be modified.")

    @staticmethod
    def create_quotation(db: Session, payload: QuotationCreate) -> Quotation:
        customer = QuotationService._get_customer(db, payload.customer_id)
        quotation = Quotation(
            quotation_number=QuotationService._build_quotation_number(db),
            customer_id=customer.id,
            customer_name=customer.name,
            customer_mobile=customer.mobile,
            customer_address=customer.address,
            model_name=payload.model_name,
            invoice_value=payload.invoice_value,
            insurance=payload.insurance,
            rto=payload.rto,
            tcs=payload.tcs,
            fast_tag=payload.fast_tag,
            extended_warranty=payload.extended_warranty,
            accessories=payload.accessories,
            vas=payload.vas,
            customer_advisor=payload.customer_advisor,
            advisor_mobile=payload.advisor_mobile,
            notes=payload.notes,
            status="Draft",
            total_amount=Decimal("0.00"),
        )
        db.add(quotation)
        db.flush()
        QuotationService._replace_items(db, quotation, payload.items)
        quotation.total_amount = (
            Decimal(str(quotation.invoice_value))
            + Decimal(str(quotation.insurance))
            + Decimal(str(quotation.rto))
            + Decimal(str(quotation.tcs))
            + Decimal(str(quotation.fast_tag))
            + Decimal(str(quotation.extended_warranty))
            + Decimal(str(quotation.accessories))
            + Decimal(str(quotation.vas))
            + Decimal(str(quotation.total_amount))
        ).quantize(Decimal("0.01"))
        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id)

    @staticmethod
    def list_quotations(db: Session) -> list[Quotation]:
        return list(
            db.execute(select(Quotation).order_by(Quotation.created_at.desc())).scalars().all()
        )

    @staticmethod
    def get_quotation(db: Session, quotation_id: int) -> Quotation:
        return QuotationService._load_quotation(db, quotation_id)

    @staticmethod
    def update_quotation(db: Session, quotation_id: int, payload: QuotationUpdate) -> Quotation:
        quotation = QuotationService._load_quotation(db, quotation_id)
        QuotationService._validate_editable(quotation)

        updates = payload.model_dump(exclude_unset=True)
        if "customer_id" in updates:
            customer = QuotationService._get_customer(db, updates["customer_id"])
            quotation.customer_id = customer.id
            quotation.customer_name = customer.name
            quotation.customer_mobile = customer.mobile
            quotation.customer_address = customer.address
        for field in [
            "model_name",
            "invoice_value",
            "insurance",
            "rto",
            "tcs",
            "fast_tag",
            "extended_warranty",
            "accessories",
            "vas",
            "customer_advisor",
            "advisor_mobile",
            "notes",
        ]:
            if field in updates:
                setattr(quotation, field, updates[field])
        if "items" in updates and updates["items"] is not None:
            QuotationService._replace_items(db, quotation, payload.items or [])
        quotation.total_amount = (
            Decimal(str(quotation.invoice_value))
            + Decimal(str(quotation.insurance))
            + Decimal(str(quotation.rto))
            + Decimal(str(quotation.tcs))
            + Decimal(str(quotation.fast_tag))
            + Decimal(str(quotation.extended_warranty))
            + Decimal(str(quotation.accessories))
            + Decimal(str(quotation.vas))
            + Decimal(str(quotation.total_amount if quotation.total_amount else 0))
        ).quantize(Decimal("0.01"))

        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id)

    @staticmethod
    def delete_quotation(db: Session, quotation_id: int) -> None:
        quotation = QuotationService._load_quotation(db, quotation_id)
        QuotationService._validate_editable(quotation)
        db.delete(quotation)
        db.commit()

    @staticmethod
    def add_item(db: Session, quotation_id: int, payload: QuotationItemCreate) -> Quotation:
        quotation = QuotationService._load_quotation(db, quotation_id)
        QuotationService._validate_editable(quotation)

        product = QuotationService._get_active_product(db, payload.product_id)
        rate = Decimal(str(product.selling_price))
        amount = (rate * payload.quantity).quantize(Decimal("0.01"))
        quotation.items.append(
            QuotationItem(
                product_id=product.id,
                product_name=product.name,
                quantity=payload.quantity,
                rate=rate,
                amount=amount,
            )
        )
        quotation.total_amount = (
            Decimal(str(quotation.total_amount)) + amount
        ).quantize(Decimal("0.01"))
        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id)

    @staticmethod
    def update_item(
        db: Session,
        quotation_id: int,
        item_id: int,
        payload: QuotationItemUpdate,
    ) -> Quotation:
        quotation = QuotationService._load_quotation(db, quotation_id)
        QuotationService._validate_editable(quotation)

        item = next((quotation_item for quotation_item in quotation.items if quotation_item.id == item_id), None)
        if item is None:
            raise NotFoundError("Quotation item not found.")

        updates = payload.model_dump(exclude_unset=True)
        product = item.product
        if "product_id" in updates:
            product = QuotationService._get_active_product(db, updates["product_id"])
            item.product_id = product.id
            item.product_name = product.name
        if "quantity" in updates:
            item.quantity = updates["quantity"]

        rate = Decimal(str((product or QuotationService._get_active_product(db, item.product_id)).selling_price))
        item.rate = rate
        item.amount = (rate * item.quantity).quantize(Decimal("0.01"))
        quotation.total_amount = sum(
            (Decimal(str(existing_item.amount)) for existing_item in quotation.items),
            Decimal("0.00"),
        ).quantize(Decimal("0.01"))

        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id)

    @staticmethod
    def delete_item(db: Session, quotation_id: int, item_id: int) -> Quotation:
        quotation = QuotationService._load_quotation(db, quotation_id)
        QuotationService._validate_editable(quotation)

        item = next((quotation_item for quotation_item in quotation.items if quotation_item.id == item_id), None)
        if item is None:
            raise NotFoundError("Quotation item not found.")
        if len(quotation.items) == 1:
            raise ValidationError("Quotation must contain at least one item.")

        quotation.items.remove(item)
        quotation.total_amount = sum(
            (Decimal(str(existing_item.amount)) for existing_item in quotation.items),
            Decimal("0.00"),
        ).quantize(Decimal("0.01"))

        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id)

    @staticmethod
    def reject_quotation(db: Session, quotation_id: int, payload: QuotationRejectRequest) -> Quotation:
        quotation = QuotationService._load_quotation(db, quotation_id)
        if quotation.converted_bill_id is not None:
            raise ValidationError("Converted quotations cannot be rejected.")
        quotation.status = "Rejected"
        quotation.rejection_reason = payload.reason
        quotation.rejected_at = datetime.now(timezone.utc)
        quotation.approved_at = None
        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id)

    @staticmethod
    def _convert(
        db: Session,
        quotation: Quotation,
        payload: QuotationConvertRequest | None,
        mark_converted: bool,
    ) -> tuple[Quotation, object]:
        if quotation.converted_bill_id is not None:
            bill = BillingService.get_bill(db, quotation.converted_bill_id)
            if mark_converted:
                quotation.status = "Converted"
            elif quotation.status != "Approved":
                quotation.status = "Approved"
            db.commit()
            db.refresh(quotation)
            return QuotationService.get_quotation(db, quotation.id), bill

        payload = payload or QuotationConvertRequest()
        item_metadata_by_product = {item.product_id: item for item in payload.item_metadata}
        bill_payload = BillCreate(
            customer_id=quotation.customer_id,
            items=[
                BillItemCreate(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_details=item_metadata_by_product.get(item.product_id).unit_details
                    if item.product_id in item_metadata_by_product
                    else [],
                )
                for item in quotation.items
            ],
            payment_method=payload.payment_method,
            payment_status=payload.payment_status,
            finance_company_id=payload.finance_company_id,
            payment_reference=payload.payment_reference,
            finance_reference=payload.finance_reference,
            advance_payment=payload.advance_payment,
            down_payment=payload.down_payment,
            loan_amount=payload.loan_amount,
            paid_amount=payload.paid_amount,
            payment_notes=payload.payment_notes,
            emi_detail=payload.emi_detail,
        )
        bill = BillingService.create_bill(db, bill_payload, auto_commit=False)

        quotation.converted_bill_id = bill.id
        quotation.converted_at = datetime.now(timezone.utc)
        quotation.approved_at = quotation.approved_at or quotation.converted_at
        quotation.rejected_at = None
        quotation.rejection_reason = None
        quotation.status = "Converted" if mark_converted else "Approved"

        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id), BillingService.get_bill(db, bill.id)

    @staticmethod
    def approve_quotation(db: Session, quotation_id: int) -> tuple[Quotation, object | None]:
        quotation = QuotationService._load_quotation(db, quotation_id)
        if quotation.status == "Rejected":
            raise ValidationError("Rejected quotations cannot be approved.")
        quotation.status = "Approved"
        quotation.approved_at = datetime.now(timezone.utc)
        quotation.rejected_at = None
        quotation.rejection_reason = None
        db.commit()
        db.refresh(quotation)
        return QuotationService.get_quotation(db, quotation.id), None

    @staticmethod
    def convert_to_bill(
        db: Session,
        quotation_id: int,
        payload: QuotationConvertRequest | None = None,
    ) -> tuple[Quotation, object]:
        quotation = QuotationService._load_quotation(db, quotation_id)
        if quotation.status == "Rejected":
            raise ValidationError("Rejected quotations cannot be converted.")
        return QuotationService._convert(db, quotation, payload, mark_converted=True)
