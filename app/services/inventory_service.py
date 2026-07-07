import shutil
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy import select, update
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.exceptions import NotFoundError, ValidationError
from app.models.customer import Customer
from app.models.inventory import InventoryReservation, StockTransfer
from app.models.product import Product, ProductImage, ProductSpecification
from app.models.quotation import Quotation
from app.models.warranty import Warranty
from app.schemas.inventory import InventoryReservationCreate, StockTransferCreate
from app.schemas.product import ProductCreate, ProductSpecificationCreate, ProductUpdate
from app.schemas.stock import StockAddRequest
from app.services.product_qr_service import ProductQRService


class InventoryService:
    @staticmethod
    def create_product(db: Session, payload: ProductCreate) -> Product:
        existing = db.execute(
            select(Product)
            .where(Product.name == payload.name)
            .where(Product.is_deleted.is_(False))
        ).scalar_one_or_none()
        if existing:
            raise ValidationError("Product with this name already exists.")

        product = Product(
            name=payload.name,
            description=payload.description,
            category=payload.category,
            model_number=payload.model_number,
            horse_power=payload.horse_power,
            fuel_type=payload.fuel_type,
            warranty_period=payload.warranty_period,
            current_stock=payload.current_stock,
            purchase_price=payload.purchase_price,
            selling_price=payload.selling_price,
            is_active=payload.is_active,
        )
        db.add(product)
        db.flush()
        ProductQRService.ensure_product_qr(db, product)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def list_products(db: Session, include_inactive: bool = True) -> list[Product]:
        query = select(Product).where(Product.is_deleted.is_(False))
        if not include_inactive:
            query = query.where(Product.is_active.is_(True))
        return list(db.execute(query.order_by(Product.id)).scalars().all())

    @staticmethod
    def get_product(db: Session, product_id: int) -> Product:
        product = db.execute(
            select(Product)
            .where(Product.id == product_id)
            .where(Product.is_deleted.is_(False))
        ).scalar_one_or_none()
        if product is None:
            raise NotFoundError("Product not found.")
        return product

    @staticmethod
    def get_product_detail(db: Session, product_id: int) -> Product:
        product = db.execute(
            select(Product)
            .options(selectinload(Product.images), selectinload(Product.specifications), selectinload(Product.qr))
            .where(Product.id == product_id)
            .where(Product.is_deleted.is_(False))
        ).scalar_one_or_none()
        if product is None:
            raise NotFoundError("Product not found.")
        return product

    @staticmethod
    def generate_product_qr(db: Session, product_id: int):
        return ProductQRService.generate_product_qr(db, product_id)

    @staticmethod
    def get_product_qr(db: Session, product_id: int):
        return ProductQRService.get_product_qr(db, product_id)

    @staticmethod
    def scan_product_qr(db: Session, scanned_value: str):
        return ProductQRService.scan_product_qr(db, scanned_value)

    @staticmethod
    def get_product_by_qr_code(db: Session, qr_code: str):
        return ProductQRService.get_product_by_qr_code(db, qr_code)

    @staticmethod
    def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
        product = InventoryService.get_product(db, product_id)
        updates = payload.model_dump(exclude_unset=True)
        if "name" in updates and updates["name"] != product.name:
            duplicate = db.execute(
                select(Product)
                .where(Product.name == updates["name"])
                .where(Product.is_deleted.is_(False))
            ).scalar_one_or_none()
            if duplicate and duplicate.id != product.id:
                raise ValidationError("Another product already uses this name.")
        for field, value in updates.items():
            setattr(product, field, value)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def delete_product(db: Session, product_id: int) -> Product:
        product = InventoryService.get_product(db, product_id)
        product.is_active = False
        product.is_deleted = True
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def add_product_images(
        db: Session,
        product_id: int,
        files: list[UploadFile],
        is_primary: bool = False,
    ) -> list[ProductImage]:
        product = InventoryService.get_product(db, product_id)
        if not files:
            raise ValidationError("At least one image file is required.")

        upload_root = Path(settings.product_image_upload_dir)
        product_dir = upload_root / str(product.id)
        product_dir.mkdir(parents=True, exist_ok=True)

        has_primary = db.execute(
            select(ProductImage.id)
            .where(ProductImage.product_id == product.id)
            .where(ProductImage.is_primary.is_(True))
        ).first()
        make_first_primary = is_primary or has_primary is None
        if make_first_primary:
            db.execute(
                update(ProductImage)
                .where(ProductImage.product_id == product.id)
                .values(is_primary=False)
            )

        created_images: list[ProductImage] = []
        allowed_image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".heic", ".heif"}
        for index, upload in enumerate(files):
            if not upload.filename:
                raise ValidationError("Uploaded image must include a filename.")

            original_name = Path(upload.filename).name
            extension = Path(original_name).suffix.lower()
            content_type = (upload.content_type or "").lower()
            if content_type and not content_type.startswith("image/") and extension not in allowed_image_extensions:
                raise ValidationError(
                    f"Only image uploads are allowed. Received '{upload.filename}' with content type "
                    f"'{upload.content_type or 'unknown'}'."
                )
            if extension not in allowed_image_extensions:
                raise ValidationError(
                    f"Unsupported image file extension for '{upload.filename}'. Allowed extensions are: "
                    f"{', '.join(sorted(allowed_image_extensions))}."
                )
            stored_name = f"{uuid4().hex}{extension}"
            destination = product_dir / stored_name

            with destination.open("wb") as buffer:
                shutil.copyfileobj(upload.file, buffer)

            image_url = f"/uploads/products/{product.id}/{stored_name}"
            image = ProductImage(
                product_id=product.id,
                image_url=image_url,
                is_primary=make_first_primary and index == 0,
            )
            db.add(image)
            created_images.append(image)

        db.commit()
        for image in created_images:
            db.refresh(image)
        return created_images

    @staticmethod
    def list_product_images(db: Session, product_id: int) -> list[ProductImage]:
        InventoryService.get_product(db, product_id)
        return list(
            db.execute(
                select(ProductImage)
                .where(ProductImage.product_id == product_id)
                .order_by(ProductImage.is_primary.desc(), ProductImage.id.asc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def add_product_specification(
        db: Session, product_id: int, payload: ProductSpecificationCreate
    ) -> ProductSpecification:
        product = InventoryService.get_product(db, product_id)
        specification = ProductSpecification(
            product_id=product.id,
            spec_key=payload.spec_key,
            spec_value=payload.spec_value,
        )
        db.add(specification)
        db.commit()
        db.refresh(specification)
        return specification

    @staticmethod
    def list_product_specifications(db: Session, product_id: int) -> list[ProductSpecification]:
        InventoryService.get_product(db, product_id)
        return list(
            db.execute(
                select(ProductSpecification)
                .where(ProductSpecification.product_id == product_id)
                .order_by(ProductSpecification.id.asc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def add_stock(db: Session, payload: StockAddRequest) -> Product:
        product = InventoryService.get_product(db, payload.product_id)
        if not product.is_active:
            raise NotFoundError("Active product not found.")
        product.current_stock += payload.quantity
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def create_stock_transfer(db: Session, payload: StockTransferCreate) -> StockTransfer:
        product = InventoryService.get_product(db, payload.product_id)
        if payload.quantity <= 0:
            raise ValidationError("Quantity must be greater than zero.")
        transfer = StockTransfer(
            product_id=payload.product_id,
            from_warehouse_id=payload.from_warehouse_id,
            to_warehouse_id=payload.to_warehouse_id,
            quantity=payload.quantity,
            transfer_type=payload.transfer_type,
            notes=payload.notes,
            status="Pending",
        )
        db.add(transfer)
        db.commit()
        db.refresh(transfer)
        return transfer

    @staticmethod
    def list_stock_transfers(db: Session) -> list[StockTransfer]:
        return list(db.execute(select(StockTransfer).order_by(StockTransfer.created_at.desc())).scalars().all())

    @staticmethod
    def reserve_product(db: Session, payload: InventoryReservationCreate) -> InventoryReservation:
        product = InventoryService.get_product(db, payload.product_id)
        if product is None:
            raise NotFoundError("Product not found.")
        customer = db.get(Customer, payload.customer_id) if payload.customer_id else None
        quotation = db.get(Quotation, payload.quotation_id) if payload.quotation_id else None
        if payload.customer_id and customer is None:
            raise NotFoundError("Customer not found.")
        if payload.quotation_id and quotation is None:
            raise NotFoundError("Quotation not found.")
        now = datetime.now(timezone.utc)
        reservation = InventoryReservation(
            reservation_number=f"RES-{now.timestamp():.0f}",
            customer_id=payload.customer_id,
            product_id=payload.product_id,
            quotation_id=payload.quotation_id,
            reserved_by=payload.reserved_by or (customer.name if customer else "System"),
            reserved_at=now,
            expiry_time=payload.expiry_time,
            status=payload.status,
        )
        db.add(reservation)
        db.commit()
        db.refresh(reservation)
        return reservation

    @staticmethod
    def list_reservations(db: Session) -> list[InventoryReservation]:
        return list(db.execute(select(InventoryReservation).order_by(InventoryReservation.reserved_at.desc())).scalars().all())

    @staticmethod
    def get_low_stock_products(db: Session) -> list[Product]:
        return list(
            db.execute(
                select(Product)
                .where(Product.is_deleted.is_(False))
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
        from app.models.service_record import ServiceSchedule
        from app.services.warranty_service import WarrantyService

        total_customers = db.execute(select(func.count(Customer.id))).scalar_one()
        total_products = db.execute(
            select(func.count(Product.id)).where(Product.is_deleted.is_(False))
        ).scalar_one()
        current_stock_value = db.execute(
            select(func.coalesce(func.sum(Product.current_stock * Product.purchase_price), 0))
            .where(Product.is_deleted.is_(False))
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
            .where(Product.is_deleted.is_(False))
            .where(Product.is_active.is_(True))
            .where(Product.current_stock < settings.low_stock_threshold)
        ).scalar_one()
        active_warranties = db.execute(
            select(func.count(Warranty.id)).where(Warranty.status.in_(["active", "Active"]))
        ).scalar_one()
        pending_payment_bills = db.execute(
            select(func.count(Bill.id)).where(Bill.payment_status.in_(["Pending", "Partially Paid"]))
        ).scalar_one()
        financed_bills = db.execute(
            select(func.count(Bill.id)).where(Bill.payment_status == "Financed")
        ).scalar_one()
        scheduled_services = db.execute(
            select(func.count(ServiceSchedule.id)).where(ServiceSchedule.status == "Scheduled")
        ).scalar_one()
        warranty_expiry_alerts = WarrantyService.list_expiring_warranties(db, days=30)

        return {
            "total_customers": int(total_customers or 0),
            "total_products": int(total_products or 0),
            "current_stock_value": Decimal(str(current_stock_value or 0)).quantize(Decimal("0.01")),
            "todays_sales": Decimal(str(todays_sales or 0)).quantize(Decimal("0.01")),
            "low_stock_products": int(low_stock_count or 0),
            "active_warranties": int(active_warranties or 0),
            "pending_payment_bills": int(pending_payment_bills or 0),
            "financed_bills": int(financed_bills or 0),
            "scheduled_services": int(scheduled_services or 0),
            "warranty_expiry_alerts": warranty_expiry_alerts,
        }
