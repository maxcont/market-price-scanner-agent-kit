from __future__ import annotations

from src.models.listing import Listing
import pandas as pd


def calculate_price_stats(listings: list[Listing]) -> dict:
    prices = [item.price for item in listings if item.price is not None and item.price >= 0]

    if not prices:
        return {
            "count": 0,
            "min_price": None,
            "max_price": None,
            "avg_price": None,
            "median_price": None,
        }

    series = pd.Series(prices)

    return {
        "count": int(series.count()),
        "min_price": float(series.min()),
        "max_price": float(series.max()),
        "avg_price": float(series.mean()),
        "median_price": float(series.median()),
    }
