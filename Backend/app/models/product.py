from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("purchase_price > 0", name="ck_products_purchase_price"),
        CheckConstraint("selling_price > 0", name="ck_products_selling_price"),
        CheckConstraint("current_stock >= 0", name="ck_products_current_stock"),
        Index("ix_products_active_stock", "is_active", "current_stock"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    model_number: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    horse_power: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fuel_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    warranty_period: Mapped[str | None] = mapped_column(String(100), nullable=True)
    current_stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    purchase_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    selling_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    bill_items = relationship("BillItem", back_populates="product")
    quotation_items = relationship("QuotationItem", back_populates="product")
    warranties = relationship("Warranty", back_populates="product")
    service_records = relationship("ServiceRecord", back_populates="product")
    customer_products = relationship("CustomerProduct", back_populates="product")
    service_schedules = relationship("ServiceSchedule", back_populates="product")
    product_location = relationship("ProductLocation", back_populates="product", uselist=False, cascade="all, delete-orphan")
    inventory_movements = relationship("InventoryMovement", back_populates="product", cascade="all, delete-orphan")
    stock_transfers = relationship("StockTransfer", back_populates="product", cascade="all, delete-orphan")
    inventory_reservations = relationship("InventoryReservation", back_populates="product", cascade="all, delete-orphan")
    qr = relationship(
        "ProductQR",
        back_populates="product",
        cascade="all, delete-orphan",
        uselist=False,
    )
    images = relationship(
        "ProductImage",
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductImage.id",
    )
    specifications = relationship(
        "ProductSpecification",
        back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductSpecification.id",
    )


class ProductImage(Base):
    __tablename__ = "product_images"
    __table_args__ = (
        Index("ix_product_images_product_id", "product_id"),
        Index("ix_product_images_product_primary", "product_id", "is_primary"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    product = relationship("Product", back_populates="images")


class ProductSpecification(Base):
    __tablename__ = "product_specifications"
    __table_args__ = (Index("ix_product_specifications_product_id", "product_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    spec_key: Mapped[str] = mapped_column(String(100), nullable=False)
    spec_value: Mapped[str] = mapped_column(String(500), nullable=False)

    product = relationship("Product", back_populates="specifications")


class ProductQR(Base):
    __tablename__ = "product_qr"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    qr_code: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    qr_image: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    product = relationship("Product", back_populates="qr")
