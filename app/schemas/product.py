from datetime import datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.schemas.common import ORMBaseModel


class ProductBase(ORMBaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    category: str | None = Field(default=None, max_length=100)
    model_number: str | None = Field(default=None, max_length=100)
    horse_power: str | None = Field(default=None, max_length=50)
    fuel_type: str | None = Field(default=None, max_length=50)
    warranty_period: str | None = Field(default=None, max_length=100)
    current_stock: int = Field(default=0, ge=0)
    purchase_price: Decimal = Field(gt=0)
    selling_price: Decimal = Field(gt=0)
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return value.strip()

    @field_validator(
        "description",
        "category",
        "model_number",
        "horse_power",
        "fuel_type",
        "warranty_period",
    )
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        stripped = value.strip()
        return stripped or None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ORMBaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=5000)
    category: str | None = Field(default=None, max_length=100)
    model_number: str | None = Field(default=None, max_length=100)
    horse_power: str | None = Field(default=None, max_length=50)
    fuel_type: str | None = Field(default=None, max_length=50)
    warranty_period: str | None = Field(default=None, max_length=100)
    current_stock: int | None = Field(default=None, ge=0)
    purchase_price: Decimal | None = Field(default=None, gt=0)
    selling_price: Decimal | None = Field(default=None, gt=0)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else value

    @field_validator(
        "description",
        "category",
        "model_number",
        "horse_power",
        "fuel_type",
        "warranty_period",
    )
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        stripped = value.strip()
        return stripped or None


class ProductImageRead(ORMBaseModel):
    id: int
    product_id: int
    image_url: str
    is_primary: bool
    created_at: datetime


class ProductSpecificationCreate(ORMBaseModel):
    spec_key: str = Field(min_length=1, max_length=100)
    spec_value: str = Field(min_length=1, max_length=500)

    @field_validator("spec_key", "spec_value")
    @classmethod
    def normalize_spec_text(cls, value: str) -> str:
        return value.strip()


class ProductSpecificationRead(ORMBaseModel):
    id: int
    product_id: int
    spec_key: str
    spec_value: str


class ProductQRRead(ORMBaseModel):
    id: int
    product_id: int
    qr_code: str
    qr_image: str
    created_at: datetime


class ProductQRScanRequest(ORMBaseModel):
    qr_value: str = Field(min_length=1, max_length=1000)


class ProductRead(ORMBaseModel):
    id: int
    name: str
    description: str | None
    category: str | None
    model_number: str | None
    horse_power: str | None
    fuel_type: str | None
    warranty_period: str | None
    current_stock: int
    purchase_price: Decimal
    selling_price: Decimal
    created_at: datetime
    updated_at: datetime
    is_active: bool
    is_deleted: bool = False


class ProductDetailRead(ProductRead):
    images: list[ProductImageRead] = Field(default_factory=list)
    specifications: list[ProductSpecificationRead] = Field(default_factory=list)
    qr: ProductQRRead | None = None
