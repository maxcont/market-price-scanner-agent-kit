from __future__ import annotations

import requests

HTTP_TIMEOUT = 15

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36 MarketPriceScanner/1.0"
    ),
    "Accept-Language": "it-IT,it;q=0.9,en;q=0.8",
}


def get_json(
    url: str,
    params: dict | None = None,
    session: requests.Session | None = None,
    extra_headers: dict | None = None,
) -> dict:
    """Esegue una GET JSON con timeout e gestione errori HTTP."""
    client = session or requests
    headers = {**DEFAULT_HEADERS, **(extra_headers or {})}

    response = client.get(
        url,
        params=params,
        headers=headers,
        timeout=HTTP_TIMEOUT,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"HTTP {response.status_code} da {url}: {response.text[:200]}"
        )

    return response.json()
