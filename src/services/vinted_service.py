from __future__ import annotations

import requests

from src.models.listing import Listing
from src.services.http_client import DEFAULT_HEADERS, HTTP_TIMEOUT, get_json
from src.services.listing_labels import normalize_condition, seller_from_vinted_user


VINTED_BASE_URL = "https://www.vinted.it/api/v2/catalog/items"
VINTED_HOME_URL = "https://www.vinted.it/"
VINTED_PAGE_SIZE = 96


def _to_float(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return float(str(value).replace(",", ".").strip())
    except ValueError:
        return None


def _create_vinted_session() -> requests.Session:
    """Bootstrap sessione anonima: Vinted richiede cookie dalla homepage."""
    session = requests.Session()
    session.headers.update(DEFAULT_HEADERS)
    session.get(VINTED_HOME_URL, timeout=HTTP_TIMEOUT)
    return session


def _parse_item(item: dict) -> Listing:
    price_obj = item.get("price") or {}
    photos = item.get("photos") or []
    brand = item.get("brand_title")
    title = item.get("title") or "Senza titolo"
    if brand and brand.lower() not in title.lower():
        title = f"{brand} — {title}"

    user = item.get("user") or {}

    return Listing(
        source="Vinted",
        title=title,
        price=_to_float(price_obj.get("amount")),
        currency=price_obj.get("currency_code") or "EUR",
        url=item.get("url"),
        image_url=photos[0].get("url") if photos else None,
        location=None,
        region=None,
        seller_type=seller_from_vinted_user(user),
        condition=normalize_condition(item.get("status")),
        year=None,
        mileage=None,
        published_at=None,
        raw=item,
    )


def search_vinted(query: str, limit: int = 96) -> list[Listing]:
    """Cerca annunci su Vinted, recuperando più pagine se necessario."""
    session = _create_vinted_session()
    api_headers = {
        "Accept": "application/json, text/plain, */*",
        "Referer": f"{VINTED_HOME_URL}catalog?search_text={query.replace(' ', '+')}",
    }

    listings: list[Listing] = []
    page = 1

    while len(listings) < limit:
        per_page = min(VINTED_PAGE_SIZE, limit - len(listings))
        params = {
            "page": page,
            "per_page": per_page,
            "search_text": query,
            "order": "relevance",
        }

        data = get_json(
            VINTED_BASE_URL,
            params=params,
            session=session,
            extra_headers=api_headers,
        )
        items = data.get("items") or []
        if not items:
            break

        for item in items:
            listings.append(_parse_item(item))

        if len(items) < per_page:
            break

        page += 1

    return listings[:limit]
