from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import InsufficientStockError, NotFoundError, ValidationError
from app.models.bill import Bill
from app.models.bill_item import BillItem
from app.models.customer import Customer
from app.models.product import Product
from app.schemas.bill import BillCreate
from app.services.warranty_service import WarrantyService


class BillingService:
    @staticmethod
    def _build_bill_number() -> str:
        return f"BILL-{datetime.now(timezone.utc):%Y%m%d}-{uuid4().hex[:8].upper()}"

    @staticmethod
    def create_bill(db: Session, payload: BillCreate) -> Bill:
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
            customer_name=customer.name,
            total_amount=Decimal("0.00"),
        )
        db.add(bill)
        db.flush()

        total_amount = Decimal("0.00")
        for product_id, quantity in quantities.items():
            product = products[product_id]
            rate = Decimal(str(product.selling_price))
            amount = (rate * quantity).quantize(Decimal("0.01"))
            product.current_stock -= quantity
            total_amount += amount
            bill.items.append(BillItem(
                product_id=product.id,
                quantity=quantity,
                rate=rate,
                amount=amount,
                product_name=product.name,
            ))

        bill.total_amount = total_amount.quantize(Decimal("0.01"))
        WarrantyService.create_sale_coverage(db, bill, products)
        db.commit()
        db.refresh(bill)
        return BillingService.get_bill(db, bill.id)

    @staticmethod
    def list_bills(db: Session) -> list[Bill]:
        return list(db.execute(select(Bill).order_by(Bill.created_at.desc())).scalars().all())

    @staticmethod
    def get_bill(db: Session, bill_id: int) -> Bill:
        bill = db.execute(
            select(Bill).where(Bill.id == bill_id).options(selectinload(Bill.items))
        ).scalar_one_or_none()
        if bill is None:
            raise NotFoundError("Bill not found.")
        return bill
