"""Contracts of the public market data services. Only fields the UI relies on are described."""

from pydantic import BaseModel, Field


class WidgetCategory(BaseModel):
    id: str
    name: str
    items: list[str] = Field(min_length=1)


class Instrument(BaseModel):
    code: str = Field(min_length=1)
    # Fiat currencies come without a display name.
    display_name: str | None = Field(alias="displayName", default=None)
    type: str
    image: str | None = None


class Price(BaseModel):
    base: str = Field(min_length=1)
    quote: str
    timestamp: int
    open: float
    close: float
    high: float
    low: float
    change_percent: float = Field(alias="changePercent")
