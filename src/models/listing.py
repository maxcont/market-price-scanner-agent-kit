from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Listing:
    source: str
    title: str
    price: float | None = None
    currency: str | None = "EUR"
    url: str | None = None
    image_url: str | None = None
    location: str | None = None
    region: str | None = None
    seller_type: str | None = None
    condition: str | None = None
    year: int | None = None
    mileage: int | None = None
    published_at: str | None = None
    raw: dict[str, Any] | None = None
