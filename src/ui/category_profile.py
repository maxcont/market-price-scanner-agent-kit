from __future__ import annotations

# Categorie Subito con km/anno tipici (motori e simili)
VEHICLE_CATEGORY_KEYS = frozenset(
    {
        "1", "2", "3", "4", "5", "22", "34", "36",  # motori, nautica, camper...
    }
)


def infer_profile(category_key: str, filter_defs: list[dict] | None = None) -> dict:
    """
    Profilo UI in base alla categoria.
    vehicle: mostra km, anno, pesi km/età
    generic: solo prezzo e filtri testuali
    """
    filter_uris = set()
    filter_qs = set()
    for f in filter_defs or []:
        if f.get("uri"):
            filter_uris.add(f["uri"])
        if f.get("query_string"):
            filter_qs.add(f["query_string"])
        for bound in ("min", "max"):
            nested = f.get(bound)
            if isinstance(nested, dict) and nested.get("query_string"):
                filter_qs.add(nested["query_string"])

    has_mileage = "/mileage" in filter_uris or "ms" in filter_qs or "me" in filter_qs
    has_year = "/year" in filter_uris or "ys" in filter_qs or "ye" in filter_qs
    is_vehicle = category_key in VEHICLE_CATEGORY_KEYS or has_mileage or has_year

    return {
        "kind": "vehicle" if is_vehicle else "generic",
        "has_mileage": has_mileage,
        "has_year": has_year,
        "show_km_weights": is_vehicle,
    }
