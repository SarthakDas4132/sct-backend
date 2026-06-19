from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundError, ValidationError
from app.models.customer import Customer
from app.models.product import Product
from app.models.warranty import Warranty
from app.schemas.product import ProductCreate, ProductUpdate
from app.schemas.stock import StockAddRequest


class InventoryService:
    @staticmethod
    def create_product(db: Session, payload: ProductCreate) -> Product:
        existing = db.execute(select(Product).where(Product.name == payload.name)).scalar_one_or_none()
        if existing:
            raise ValidationError("Product with this name already exists.")

        product = Product(
            name=payload.name,
            current_stock=payload.current_stock,
            purchase_price=payload.purchase_price,
            selling_price=payload.selling_price,
            is_active=payload.is_active,
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def list_products(db: Session, include_inactive: bool = True) -> list[Product]:
        query = select(Product)
        if not include_inactive:
            query = query.where(Product.is_active.is_(True))
        return list(db.execute(query.order_by(Product.id)).scalars().all())

    @staticmethod
    def get_product(db: Session, product_id: int) -> Product:
        product = db.get(Product, product_id)
        if product is None:
            raise NotFoundError("Product not found.")
        return product

    @staticmethod
    def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
        product = InventoryService.get_product(db, product_id)
        updates = payload.model_dump(exclude_unset=True)
        if "name" in updates and updates["name"] != product.name:
            duplicate = db.execute(select(Product).where(Product.name == updates["name"])).scalar_one_or_none()
            if duplicate and duplicate.id != product.id:
                raise ValidationError("Another product already uses this name.")
        for field, value in updates.items():
            setattr(product, field, value)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def soft_delete_product(db: Session, product_id: int) -> Product:
        product = InventoryService.get_product(db, product_id)
        product.is_active = False
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def add_stock(db: Session, payload: StockAddRequest) -> Product:
        product = db.get(Product, payload.product_id)
        if product is None or not product.is_active:
            raise NotFoundError("Active product not found.")
        product.current_stock += payload.quantity
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def get_low_stock_products(db: Session) -> list[Product]:
        return list(
            db.execute(
                select(Product)
                .where(Product.is_active.is_(True))
                .where(Product.current_stock < settings.low_stock_threshold)
                .order_by(Product.current_stock.asc(), Product.id.asc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def get_dashboard_summary(db: Session) -> dict[str, object]:
        from datetime import datetime, time, timezone
        from decimal import Decimal

        from sqlalchemy import and_, func

        from app.models.bill import Bill

        total_customers = db.execute(select(func.count(Customer.id))).scalar_one()
        total_products = db.execute(select(func.count(Product.id))).scalar_one()
        current_stock_value = db.execute(
            select(func.coalesce(func.sum(Product.current_stock * Product.purchase_price), 0))
            .where(Product.is_active.is_(True))
        ).scalar_one()

        today = datetime.now(timezone.utc).date()
        start_of_day = datetime.combine(today, time.min, tzinfo=timezone.utc)
        end_of_day = datetime.combine(today, time.max, tzinfo=timezone.utc)
        todays_sales = db.execute(
            select(func.coalesce(func.sum(Bill.total_amount), 0)).where(
                and_(Bill.created_at >= start_of_day, Bill.created_at <= end_of_day)
            )
        ).scalar_one()

        low_stock_count = db.execute(
            select(func.count(Product.id))
            .where(Product.is_active.is_(True))
            .where(Product.current_stock < settings.low_stock_threshold)
        ).scalar_one()
        active_warranties = db.execute(
            select(func.count(Warranty.id)).where(Warranty.status == "active")
        ).scalar_one()

        return {
            "total_customers": int(total_customers or 0),
            "total_products": int(total_products or 0),
            "current_stock_value": Decimal(str(current_stock_value or 0)).quantize(Decimal("0.01")),
            "todays_sales": Decimal(str(todays_sales or 0)).quantize(Decimal("0.01")),
            "low_stock_products": int(low_stock_count or 0),
            "active_warranties": int(active_warranties or 0),
        }
