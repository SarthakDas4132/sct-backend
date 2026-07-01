from datetime import datetime

from pydantic import Field

from app.schemas.common import ORMBaseModel


class AccessoryCategoryCreate(ORMBaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)


class AccessoryCategoryRead(ORMBaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime


class AccessoryCreate(ORMBaseModel):
    category_id: int
    name: str = Field(min_length=1, max_length=255)
    code: str | None = Field(default=None, max_length=64)
    description: str | None = Field(default=None, max_length=2000)
    price: float = Field(gt=0)
    current_stock: int = Field(default=0, ge=0)
    is_active: bool = True


class AccessoryRead(ORMBaseModel):
    id: int
    category_id: int
    name: str
    code: str | None
    description: str | None
    price: float
    current_stock: int
    is_active: bool
    created_at: datetime


class AccessoryLocationCreate(ORMBaseModel):
    accessory_id: int
    warehouse_id: int | None = None
    zone_id: int | None = None
    rack_id: int | None = None
    shelf_id: int | None = None
    compartment_id: int | None = None
    location_code: str | None = None


class AccessoryLocationRead(ORMBaseModel):
    id: int
    accessory_id: int
    warehouse_id: int | None
    zone_id: int | None
    rack_id: int | None
    shelf_id: int | None
    compartment_id: int | None
    location_code: str | None
