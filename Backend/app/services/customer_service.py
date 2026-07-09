from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError, ValidationError
from app.models.bill import Bill
from app.models.bill_item import BillItem
from app.models.customer import Customer
from app.services.customer_qr_service import CustomerQRService
from app.schemas.customer import CustomerCreate, CustomerUpdate, PurchasedProductRead


class CustomerService:
    @staticmethod
    def _build_customer_code() -> str:
        return f"CUST-{uuid4().hex[:8].upper()}"

    @staticmethod
    def create_customer(db: Session, payload: CustomerCreate) -> Customer:
        existing = db.execute(select(Customer).where(Customer.mobile == payload.mobile)).scalar_one_or_none()
        if existing:
            raise ValidationError("Customer with this mobile number already exists.")
        customer = Customer(customer_code=CustomerService._build_customer_code(), **payload.model_dump())
        db.add(customer)
        db.flush()
        CustomerQRService.ensure_customer_qr(db, customer)
        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def list_customers(db: Session) -> list[Customer]:
        return list(db.execute(select(Customer).order_by(Customer.created_at.desc())).scalars().all())

    @staticmethod
    def get_customer(db: Session, customer_id: int) -> Customer:
        customer = db.get(Customer, customer_id)
        if customer is None:
            raise NotFoundError("Customer not found.")
        return customer

    @staticmethod
    def update_customer(db: Session, customer_id: int, payload: CustomerUpdate) -> Customer:
        customer = CustomerService.get_customer(db, customer_id)
        updates = payload.model_dump(exclude_unset=True)
        if "mobile" in updates and updates["mobile"] != customer.mobile:
            duplicate = db.execute(select(Customer).where(Customer.mobile == updates["mobile"])).scalar_one_or_none()
            if duplicate and duplicate.id != customer.id:
                raise ValidationError("Another customer already uses this mobile number.")
        for field, value in updates.items():
            setattr(customer, field, value)
        db.commit()
        db.refresh(customer)
        return customer

    @staticmethod
    def search_by_mobile(db: Session, mobile: str) -> list[Customer]:
        return list(
            db.execute(
                select(Customer)
                .where(Customer.mobile.ilike(f"%{mobile.strip()}%"))
                .order_by(Customer.created_at.desc())
            ).scalars().all()
        )

    @staticmethod
    def get_profile(db: Session, customer_id: int) -> dict[str, object]:
        customer = db.execute(
            select(Customer)
            .where(Customer.id == customer_id)
            .options(
                selectinload(Customer.bills).selectinload(Bill.items),
                selectinload(Customer.warranties),
                selectinload(Customer.service_records),
                selectinload(Customer.qr),
            )
        ).scalar_one_or_none()
        if customer is None:
            raise NotFoundError("Customer not found.")

        purchased_rows = db.execute(
            select(Bill, BillItem)
            .join(BillItem, BillItem.bill_id == Bill.id)
            .where(Bill.customer_id == customer_id)
            .order_by(Bill.created_at.desc())
        ).all()

        purchased_products = [
            PurchasedProductRead(
                bill_id=bill.id,
                bill_number=bill.bill_number,
                product_id=item.product_id,
                product_name=item.product_name,
                quantity=item.quantity,
                rate=item.rate,
                amount=item.amount,
                purchase_date=bill.created_at,
            )
            for bill, item in purchased_rows
        ]

        return {
            "customer": customer,
            "purchased_products": purchased_products,
            "bill_history": sorted(customer.bills, key=lambda b: b.created_at, reverse=True),
            "warranties": sorted(customer.warranties, key=lambda w: w.expiry_date, reverse=True),
            "service_history": sorted(customer.service_records, key=lambda s: s.service_date, reverse=True),
            "qr": customer.qr,
        }
