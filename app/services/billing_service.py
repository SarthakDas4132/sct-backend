from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import InsufficientStockError, NotFoundError, ValidationError
from app.models.bill import Bill, BillEMIDetail, FinanceCompany
from app.models.bill_item import BillItem
from app.models.customer import Customer
from app.models.product import Product
from app.schemas.bill import BillCreate, FinanceCompanyCreate
from app.services.warranty_service import WarrantyService


class BillingService:
    PAYMENT_STATUS_PARTIAL = "Partially Paid"
    PAYMENT_STATUS_FINANCED = "Financed"

    @staticmethod
    def _build_bill_number() -> str:
        return f"BILL-{datetime.now(timezone.utc):%Y%m%d}-{uuid4().hex[:8].upper()}"

    @staticmethod
    def _quantize(value: Decimal | int | float | str | None) -> Decimal:
        return Decimal(str(value or 0)).quantize(Decimal("0.01"))

    @staticmethod
    def _resolve_finance_company(db: Session, finance_company_id: int | None) -> FinanceCompany | None:
        if finance_company_id is None:
            return None
        company = db.get(FinanceCompany, finance_company_id)
        if company is None or not company.is_active:
            raise NotFoundError("Finance company not found.")
        return company

    @staticmethod
    def _resolve_payment_status(
        total_amount: Decimal,
        payment_method: str,
        payment_status: str | None,
        advance_payment: Decimal,
        down_payment: Decimal,
        loan_amount: Decimal,
        paid_amount: Decimal,
    ) -> tuple[str, Decimal]:
        received_amount = (advance_payment + down_payment + loan_amount + paid_amount).quantize(Decimal("0.01"))
        if received_amount > total_amount:
            raise ValidationError("Payment values cannot exceed the bill total.")

        balance_amount = (total_amount - received_amount).quantize(Decimal("0.01"))
        if payment_status:
            return payment_status, balance_amount
        if payment_method in {"Loan", "Loan / Finance", "Loan / Finance Payment"} and loan_amount > 0 and balance_amount == Decimal("0.00"):
            return BillingService.PAYMENT_STATUS_FINANCED, balance_amount
        if balance_amount == Decimal("0.00"):
            return "Paid", balance_amount
        if received_amount > Decimal("0.00"):
            return BillingService.PAYMENT_STATUS_PARTIAL, balance_amount
        return "Pending", balance_amount

    @staticmethod
    def _prepare_bill(
        db: Session,
        payload: BillCreate,
    ) -> tuple[Bill, dict[int, Product], list[tuple[BillItem, list]]]:
        quantities: dict[int, int] = defaultdict(int)
        for item in payload.items:
            quantities[item.product_id] += item.quantity

        if not quantities:
            raise ValidationError("Bill must contain at least one item.")

        customer = db.execute(
            select(Customer).where(Customer.id == payload.customer_id)
        ).scalar_one_or_none()
        if customer is None:
            raise NotFoundError("Customer not found.")
        finance_company = BillingService._resolve_finance_company(db, payload.finance_company_id)

        products = {}
        for product_id in quantities:
            product = db.execute(
                select(Product)
                .where(Product.id == product_id)
                .where(Product.is_deleted.is_(False))
                .where(Product.is_active.is_(True))
            ).scalar_one_or_none()
            if product is None:
                raise NotFoundError(f"Product {product_id} not found or inactive.")
            products[product_id] = product

        for product_id, quantity in quantities.items():
            product = products[product_id]
            if product.current_stock < quantity:
                raise InsufficientStockError(
                    f"Insufficient stock for {product.name}. Available: {product.current_stock}."
                )

        bill = Bill(
            bill_number=BillingService._build_bill_number(),
            customer_id=customer.id,
            finance_company_id=finance_company.id if finance_company else None,
            customer_name=payload.customer_name or customer.name,
            total_amount=Decimal("0.00"),
            payment_method=payload.payment_method,
            payment_reference=payload.payment_reference,
            finance_reference=payload.finance_reference,
            finance_company_name=finance_company.name if finance_company else None,
            advance_payment=BillingService._quantize(payload.advance_payment),
            down_payment=BillingService._quantize(payload.down_payment),
            loan_amount=BillingService._quantize(payload.loan_amount),
            paid_amount=BillingService._quantize(payload.paid_amount),
            payment_notes=payload.payment_notes,
        )
        db.add(bill)
        db.flush()

        total_amount = Decimal("0.00")
        bill_item_units: list[tuple[BillItem, list]] = []
        for item in payload.items:
            product = products[item.product_id]
            quantity = item.quantity
            rate = Decimal(str(product.selling_price))
            amount = (rate * quantity).quantize(Decimal("0.01"))
            product.current_stock -= quantity
            total_amount += amount
            bill_item = BillItem(
                product_id=product.id,
                quantity=quantity,
                rate=rate,
                amount=amount,
                product_name=product.name,
            )
            bill.items.append(bill_item)
            bill_item_units.append((bill_item, item.unit_details))

        bill.total_amount = total_amount.quantize(Decimal("0.01"))
        payment_status, balance_amount = BillingService._resolve_payment_status(
            bill.total_amount,
            bill.payment_method,
            payload.payment_status,
            bill.advance_payment,
            bill.down_payment,
            bill.loan_amount,
            bill.paid_amount,
        )
        bill.payment_status = payment_status
        bill.balance_amount = balance_amount

        if payload.emi_detail is not None:
            bill.emi_detail = BillEMIDetail(**payload.emi_detail.model_dump())

        db.flush()
        return bill, products, bill_item_units

    @staticmethod
    def create_bill(db: Session, payload: BillCreate, *, auto_commit: bool = True) -> Bill:
        bill, products, bill_item_units = BillingService._prepare_bill(db, payload)
        WarrantyService.create_sale_coverage(db, bill, products, bill_item_units)
        if auto_commit:
            db.commit()
            db.refresh(bill)
            return BillingService.get_bill(db, bill.id)
        db.flush()
        return bill

    @staticmethod
    def list_bills(db: Session) -> list[Bill]:
        return list(db.execute(select(Bill).order_by(Bill.created_at.desc())).scalars().all())

    @staticmethod
    def get_bill(db: Session, bill_id: int) -> Bill:
        bill = db.execute(
            select(Bill)
            .where(Bill.id == bill_id)
            .options(selectinload(Bill.items), selectinload(Bill.emi_detail))
        ).scalar_one_or_none()
        if bill is None:
            raise NotFoundError("Bill not found.")
        return bill

    @staticmethod
    def create_finance_company(db: Session, payload: FinanceCompanyCreate) -> FinanceCompany:
        existing = db.execute(
            select(FinanceCompany).where(FinanceCompany.name.ilike(payload.name))
        ).scalar_one_or_none()
        if existing is not None:
            raise ValidationError("Finance company already exists.")
        company = FinanceCompany(**payload.model_dump())
        db.add(company)
        db.commit()
        db.refresh(company)
        return company

    @staticmethod
    def list_finance_companies(db: Session) -> list[FinanceCompany]:
        return list(
            db.execute(select(FinanceCompany).order_by(FinanceCompany.name.asc())).scalars().all()
        )
