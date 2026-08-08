from __future__ import annotations

from src.models.listing import Listing
from src.services.http_client import get_json
from src.services.listing_labels import normalize_condition, seller_from_advertiser


SUBITO_BASE_URL = "https://hades.subito.it/v1/search/items"
SUBITO_PAGE_SIZE = 30


def _feature_value(features: list[dict], uri: str) -> str | None:
    """Valore grezzo (key o value) — usato per prezzo, km, anno."""
    feature = next((f for f in features if f.get("uri") == uri), None)
    if not feature:
        return None

    values = feature.get("values") or []
    if not values:
        return None

    return values[0].get("key") or values[0].get("value")


def _feature_label(features: list[dict], uri: str) -> str | None:
    """Etichetta leggibile (value preferito)."""
    feature = next((f for f in features if f.get("uri") == uri), None)
    if not feature:
        return None
    values = feature.get("values") or []
    if not values:
        return None
    return values[0].get("value") or values[0].get("key")


def _feature_label_any(features: list[dict], uris: tuple[str, ...]) -> str | None:
    for uri in uris:
        label = _feature_label(features, uri)
        if label:
            return label
    return None


def _to_float(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        cleaned = str(value).replace("€", "").replace(".", "").replace(",", ".").strip()
        return float(cleaned)
    except ValueError:
        return None


def _to_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(float(str(value).replace(".", "").replace(",", ".").strip()))
    except ValueError:
        return None


def _parse_ad(ad: dict) -> Listing:
    features = ad.get("features") or []

    price = _to_float(_feature_value(features, "/price"))
    mileage = _to_int(_feature_value(features, "/mileage_scalar"))
    year = _to_int(_feature_value(features, "/year"))

    geo = ad.get("geo") or {}
    location = (geo.get("town") or {}).get("value") or (geo.get("city") or {}).get("value")
    region = (geo.get("region") or {}).get("value")

    condition_raw = _feature_label_any(
        features, ("/vehicle_status", "/item_condition")
    )
    seller = seller_from_advertiser(ad.get("advertiser"))

    images = ad.get("images") or []
    image_url = None
    if images:
        image_url = images[0].get("cdn_base_url") or images[0].get("base_url")

    return Listing(
        source="Subito",
        title=ad.get("subject") or "Senza titolo",
        price=price,
        currency="EUR",
        url=(ad.get("urls") or {}).get("default"),
        image_url=image_url,
        location=location,
        region=region,
        seller_type=seller,
        condition=normalize_condition(condition_raw),
        year=year,
        mileage=mileage,
        published_at=(ad.get("dates") or {}).get("display_iso8601"),
        raw=ad,
    )


def search_subito(
    query: str,
    limit: int = 30,
    region: str | None = "15",
    category: str | None = "3",
    ad_type: str = "s",
    sort: str = "datedesc",
    title_only: bool = False,
    shipping: bool = False,
    urgent: bool = False,
    price_min: int | None = None,
    price_max: int | None = None,
    extra_params: dict[str, str] | None = None,
) -> list[Listing]:
    """Cerca annunci su Subito, recuperando più pagine se necessario."""
    listings: list[Listing] = []
    start = 0

    while len(listings) < limit:
        page_size = min(SUBITO_PAGE_SIZE, limit - len(listings))
        params: dict[str, str | int] = {
            "q": query,
            "t": ad_type,
            "qso": str(title_only).lower(),
            "ndo": "false",
            "shp": str(shipping).lower(),
            "urg": str(urgent).lower(),
            "sort": sort,
            "lim": page_size,
            "start": start,
        }
        if category:
            params["c"] = category
        if region:
            params["r"] = region
        if price_min is not None:
            params["ps"] = price_min
        if price_max is not None:
            params["pe"] = price_max
        if extra_params:
            params.update({k: v for k, v in extra_params.items() if v})

        data = get_json(SUBITO_BASE_URL, params=params)
        ads = data.get("ads") or []
        if not ads:
            break

        for ad in ads:
            listings.append(_parse_ad(ad))

        if len(ads) < page_size:
            break

        start += len(ads)

    return listings[:limit]
