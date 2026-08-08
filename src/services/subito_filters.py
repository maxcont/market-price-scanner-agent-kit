from __future__ import annotations

from functools import lru_cache
from typing import Any

from src.services.http_client import get_json

HADES_BASE = "https://hades.subito.it"

SORT_OPTIONS = [
    ("datedesc", "Più recenti"),
    ("dateasc", "Meno recenti"),
    ("priceasc", "Prezzo crescente"),
    ("pricedesc", "Prezzo decrescente"),
    ("relevance", "Rilevanza"),
]


@lru_cache(maxsize=1)
def fetch_regions() -> list[dict[str, str]]:
    """Regioni italiane da /v1/geo/regions (key = parametro r)."""
    data = get_json(f"{HADES_BASE}/v1/geo/regions")
    values = data.get("values") or []
    regions = [
        {
            "key": str(item.get("key", "")),
            "label": str(item.get("value") or item.get("label") or item.get("key", "")),
        }
        for item in values
        if item.get("key") is not None
    ]
    return sorted(regions, key=lambda r: r["label"])


@lru_cache(maxsize=1)
def fetch_categories() -> list[dict[str, str]]:
    """Elenco categorie Subito da /v1/values/categories."""
    data = get_json(f"{HADES_BASE}/v1/values/categories")
    values = data.get("values") or []
    return [
        {
            "key": str(item.get("key", "")),
            "label": str(item.get("value") or item.get("label") or item.get("key", "")),
        }
        for item in values
        if item.get("key") is not None
    ]


@lru_cache(maxsize=64)
def fetch_filter_definitions(category_id: str, ad_type: str = "s") -> list[dict[str, Any]]:
    """Definizioni filtri per categoria (da HAR: .../categories/{c}/ad_types/{t}/filters)."""
    url = f"{HADES_BASE}/v1/search/categories/{category_id}/ad_types/{ad_type}/filters"
    data = get_json(url)
    return data.get("filters") or []


def fetch_values(datasource: str, brand_key: str | None = None) -> list[dict[str, str]]:
    """
    Carica opzioni da un datasource, es. /v1/values/motorbikes/brands.
    Sostituisce {/bike/brand} con la marca selezionata.
    """
    path = datasource
    if "{/bike/brand}" in path:
        if not brand_key:
            return []
        path = path.replace("{/bike/brand}", brand_key)

    if not path.startswith("/"):
        path = f"/{path}"

    data = get_json(f"{HADES_BASE}{path}")
    values = data.get("values") or data.get("top_values") or []
    if isinstance(data, list):
        values = data

    result: list[dict[str, str]] = []
    for item in values:
        key = item.get("key")
        if key is None:
            continue
        result.append(
            {
                "key": str(key),
                "label": str(item.get("value") or item.get("label") or key),
            }
        )
    return result


def extract_query_params(filter_defs: list[dict[str, Any]]) -> dict[str, str]:
    """Mappa uri/query_string dei filtri per uso in UI dinamica."""
    params: dict[str, str] = {}
    for filt in filter_defs:
        qs = filt.get("query_string")
        if qs:
            params[qs] = filt.get("label") or qs
        for bound in ("min", "max"):
            nested = filt.get(bound)
            if isinstance(nested, dict) and nested.get("query_string"):
                params[nested["query_string"]] = f"{filt.get('label', '')} ({nested.get('label', bound)})"
    return params
