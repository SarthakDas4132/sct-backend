from datetime import datetime

from pydantic import Field

from app.schemas.common import ORMBaseModel


class InventoryMovementRead(ORMBaseModel):
    id: int
    product_id: int
    movement_type: str
    quantity: int
    reference_type: str | None
    reference_id: int | None
    notes: str | None
    created_at: datetime


class StockTransferCreate(ORMBaseModel):
    product_id: int
    from_warehouse_id: int | None = None
    to_warehouse_id: int | None = None
    quantity: int = Field(gt=0)
    transfer_type: str = Field(default="Warehouse Transfer")
    notes: str | None = None


class StockTransferRead(ORMBaseModel):
    id: int
    product_id: int
    from_warehouse_id: int | None
    to_warehouse_id: int | None
    quantity: int
    transfer_type: str
    status: str
    notes: str | None
    created_at: datetime


class InventoryReservationCreate(ORMBaseModel):
    customer_id: int | None = None
    product_id: int
    quotation_id: int | None = None
    reserved_by: str | None = None
    expiry_time: datetime | None = None
    status: str = "Reserved"


class InventoryReservationRead(ORMBaseModel):
    id: int
    reservation_number: str
    customer_id: int | None
    product_id: int
    quotation_id: int | None
    reserved_by: str | None
    reserved_at: datetime
    expiry_time: datetime | None
    status: str
