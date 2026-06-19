from datetime import datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.schemas.common import ORMBaseModel


class ProductBase(ORMBaseModel):
    name: str = Field(min_length=1, max_length=255)
    current_stock: int = Field(default=0, ge=0)
    purchase_price: Decimal = Field(gt=0)
    selling_price: Decimal = Field(gt=0)
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return value.strip()


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ORMBaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    current_stock: int | None = Field(default=None, ge=0)
    purchase_price: Decimal | None = Field(default=None, gt=0)
    selling_price: Decimal | None = Field(default=None, gt=0)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else value


class ProductRead(ORMBaseModel):
    id: int
    name: str
    current_stock: int
    purchase_price: Decimal
    selling_price: Decimal
    created_at: datetime
    updated_at: datetime
    is_active: bool
