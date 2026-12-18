from pydantic import BaseModel, ConfigDict, Field


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    quantity: int = Field(..., ge=0)
    min_stock: int = Field(default=5, ge=0)


class ItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    quantity: int | None = Field(default=None, ge=0)
    min_stock: int | None = Field(default=None, ge=0)


class ItemResponse(BaseModel):
    id: int
    name: str
    quantity: int
    min_stock: int
    low_stock_alert: bool

    model_config = ConfigDict(from_attributes=True)