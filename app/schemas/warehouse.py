from datetime import datetime

from pydantic import Field

from app.schemas.common import ORMBaseModel


class WarehouseCreate(ORMBaseModel):
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=255)
    address: str | None = Field(default=None, max_length=500)
    phone: str | None = Field(default=None, max_length=50)
    email: str | None = Field(default=None, max_length=255)
    is_active: bool = True


class WarehouseRead(ORMBaseModel):
    id: int
    code: str
    name: str
    address: str | None
    phone: str | None
    email: str | None
    is_active: bool
    created_at: datetime


class WarehouseZoneCreate(ORMBaseModel):
    warehouse_id: int
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=255)


class WarehouseZoneRead(ORMBaseModel):
    id: int
    warehouse_id: int
    code: str
    name: str


class WarehouseRackCreate(ORMBaseModel):
    zone_id: int
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=255)


class WarehouseRackRead(ORMBaseModel):
    id: int
    zone_id: int
    code: str
    name: str


class WarehouseShelfCreate(ORMBaseModel):
    rack_id: int
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=255)


class WarehouseShelfRead(ORMBaseModel):
    id: int
    rack_id: int
    code: str
    name: str


class WarehouseCompartmentCreate(ORMBaseModel):
    shelf_id: int
    code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=255)


class WarehouseCompartmentRead(ORMBaseModel):
    id: int
    shelf_id: int
    code: str
    name: str


class ProductLocationRead(ORMBaseModel):
    product_id: int
    warehouse_id: int | None
    zone_id: int | None
    rack_id: int | None
    shelf_id: int | None
    compartment_id: int | None
    location_code: str | None
    assigned_at: datetime


class ProductLocationAssign(ORMBaseModel):
    warehouse_id: int | None = None
    zone_id: int | None = None
    rack_id: int | None = None
    shelf_id: int | None = None
    compartment_id: int | None = None
