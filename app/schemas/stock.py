from pydantic import Field

from app.schemas.common import ORMBaseModel
from app.schemas.product import ProductRead


class StockAddRequest(ORMBaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class StockAddResponse(ORMBaseModel):
    message: str
    product: ProductRead


class LowStockResponse(ORMBaseModel):
    count: int
    products: list[ProductRead]

