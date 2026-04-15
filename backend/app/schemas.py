from datetime import datetime

from pydantic import BaseModel, HttpUrl, field_validator


class ProductCreate(BaseModel):
    name: str
    url: HttpUrl

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Nome do produto nao pode ser vazio")
        return cleaned


class ProductResponse(BaseModel):
    id: int
    name: str
    url: str
    current_price: float | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PriceHistoryResponse(BaseModel):
    id: int
    product_id: int
    price: float
    collected_at: datetime

    model_config = {"from_attributes": True}


class ProductWithHistory(BaseModel):
    product: ProductResponse
    history: list[PriceHistoryResponse]


class ScrapeResult(BaseModel):
    product_id: int
    price: float
    collected_at: datetime
