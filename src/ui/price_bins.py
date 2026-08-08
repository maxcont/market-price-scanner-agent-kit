from __future__ import annotations

import numpy as np
import pandas as pd


def _format_euro(value: float) -> str:
    if value >= 1_000_000:
        return f"€{value/1_000_000:.1f}M"
    if value >= 1_000:
        return f"€{value/1_000:.0f}k".replace(".0k", "k")
    return f"€{value:.0f}"


def dynamic_price_bins(prices: pd.Series, max_bins: int = 6) -> pd.Categorical:
    """Fasce di prezzo calcolate sui dati correnti (non fisse)."""
    valid = prices.dropna().astype(float)
    if valid.empty:
        return pd.Categorical([None] * len(prices), categories=[])

    lo, hi = float(valid.min()), float(valid.max())
    if lo == hi:
        label = _format_euro(lo)
        return pd.Categorical([label] * len(prices), categories=[label])

    n_bins = min(max_bins, max(3, int(np.sqrt(len(valid)))))
    edges = np.linspace(lo, hi, n_bins + 1)
    # Evita bin duplicati per pochi valori distinti
    edges = np.unique(edges)
    if len(edges) < 2:
        label = _format_euro(lo)
        return pd.Categorical([label] * len(prices), categories=[label])

    labels = [
        f"{_format_euro(edges[i])} – {_format_euro(edges[i + 1])}"
        for i in range(len(edges) - 1)
    ]

    binned = pd.cut(prices, bins=edges, labels=labels, include_lowest=True, duplicates="drop")
    return binned.astype("category")
