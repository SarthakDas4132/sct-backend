from pydantic import BaseModel, Field

class PartsConsumptionUpdate(BaseModel):
    consumed_quantity: float = Field(..., ge=0.0)
    returned_quantity: float = Field(..., ge=0.0)
    remarks: str = Field(None)
