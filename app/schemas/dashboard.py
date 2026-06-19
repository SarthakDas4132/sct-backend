from decimal import Decimal

from app.schemas.common import ORMBaseModel


class DashboardSummary(ORMBaseModel):
    total_customers: int
    total_products: int
    current_stock_value: Decimal
    todays_sales: Decimal
    low_stock_products: int
    active_warranties: int
