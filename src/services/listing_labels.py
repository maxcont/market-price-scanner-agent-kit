from __future__ import annotations


def normalize_condition(label: str | None) -> str | None:
    if not label:
        return None
    low = label.lower()
    if "nuovo" in low:
        return "Nuovo"
    if "usato" in low:
        return "Usato"
    return label


def seller_from_advertiser(advertiser: dict | None) -> str | None:
    if not advertiser:
        return None
    if advertiser.get("company"):
        return advertiser.get("shop_name") or advertiser.get("name") or "Azienda"
    return "Privato"


def seller_from_vinted_user(user: dict | None) -> str | None:
    if not user:
        return None
    if user.get("business"):
        return user.get("login") or "Azienda"
    return "Privato"
