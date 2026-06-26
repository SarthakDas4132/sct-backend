from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ORMBaseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())


class MoneyModel(ORMBaseModel):
    @staticmethod
    def quantize_decimal(value: Decimal | float | int) -> Decimal:
        return Decimal(str(value)).quantize(Decimal("0.01"))
