from decimal import Decimal

from app.schemas.common import ORMBaseModel


class DashboardSummary(ORMBaseModel):
    total_products: int
    current_stock_value: Decimal
    todays_sales: Decimal
    low_stock_count: int

