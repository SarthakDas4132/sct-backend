from decimal import Decimal

from pydantic import Field

from app.schemas.common import ORMBaseModel
from app.schemas.warranty import WarrantyExpiryAlertRead


class DashboardSummary(ORMBaseModel):
    total_customers: int
    total_products: int
    current_stock_value: Decimal
    todays_sales: Decimal
    low_stock_products: int
    active_warranties: int
    pending_payment_bills: int
    financed_bills: int
    scheduled_services: int
    warranty_expiry_alerts: list[WarrantyExpiryAlertRead] = Field(default_factory=list)
