from __future__ import annotations

import pandas as pd


def _normalize_series(series: pd.Series, invert: bool = False) -> pd.Series:
    """Normalizza in [0, 1]; con invert=True il valore minimo diventa 1 (migliore)."""
    valid = series.dropna()
    if valid.empty:
        return pd.Series([float("nan")] * len(series), index=series.index)

    lo, hi = valid.min(), valid.max()
    if lo == hi:
        norm = pd.Series(0.5, index=series.index)
    else:
        norm = (series - lo) / (hi - lo)

    if invert:
        norm = 1 - norm

    return norm.reindex(series.index)


def add_convenience_index(
    df: pd.DataFrame,
    weight_price: float = 5.0,
    weight_km: float = 3.0,
    weight_age: float = 2.0,
) -> pd.DataFrame:
    """
    Indice convenienza: più basso = migliore occasione.
    Combina prezzo (↓), km (↓) e anno (↑) con pesi configurabili.
    """
    out = df.copy()
    total_weight = weight_price + weight_km + weight_age
    if total_weight <= 0:
        out["convenience_index"] = float("nan")
        return out

    score = pd.Series(0.0, index=out.index)
    used_weight = 0.0

    if "price" in out.columns and out["price"].notna().any():
        # Prezzo basso → indice basso (migliore)
        price_score = _normalize_series(out["price"], invert=False)
        score += weight_price * price_score.fillna(0.5)
        used_weight += weight_price

    if "mileage" in out.columns and out["mileage"].notna().any():
        # Km bassi → indice basso
        km_score = _normalize_series(out["mileage"], invert=False)
        score += weight_km * km_score.fillna(0.5)
        used_weight += weight_km

    if "year" in out.columns and out["year"].notna().any():
        # Anno recente → indice basso
        year_score = _normalize_series(out["year"], invert=True)
        score += weight_age * year_score.fillna(0.5)
        used_weight += weight_age

    if used_weight > 0:
        out["convenience_index"] = (score / used_weight).round(3)
    else:
        out["convenience_index"] = float("nan")

    return out
