from __future__ import annotations

import math

import streamlit as st

from src.models.listing import Listing
import pandas as pd


def listings_to_dataframe(listings: list[Listing]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "source": item.source,
                "title": item.title,
                "price": item.price,
                "currency": item.currency,
                "location": item.location,
                "region": item.region,
                "seller_type": item.seller_type,
                "condition": item.condition,
                "year": item.year,
                "mileage": item.mileage,
                "url": item.url,
                "published_at": item.published_at,
            }
            for item in listings
        ]
    )


def format_price(value: float | None, currency: str = "EUR") -> str:
    if value is None:
        return "-"
    symbol = "€" if currency in ("EUR", None) else currency
    return f"{value:,.2f} {symbol}".replace(",", "X").replace(".", ",").replace("X", ".")


def render_price_metrics(stats: dict) -> None:
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Annunci con prezzo", stats["count"])
    col2.metric(
        "Prezzo minimo",
        format_price(stats["min_price"]) if stats["min_price"] is not None else "-",
    )
    col3.metric(
        "Prezzo massimo",
        format_price(stats["max_price"]) if stats["max_price"] is not None else "-",
    )
    col4.metric(
        "Prezzo medio",
        format_price(stats["avg_price"]) if stats["avg_price"] is not None else "-",
    )
    col5.metric(
        "Prezzo mediano",
        format_price(stats["median_price"]) if stats["median_price"] is not None else "-",
    )


def render_listing_cards(listings: list[Listing], cards_per_page: int = 6) -> None:
    if not listings:
        return

    total_pages = max(1, math.ceil(len(listings) / cards_per_page))

    if "card_page" not in st.session_state:
        st.session_state.card_page = 1

    st.session_state.card_page = min(st.session_state.card_page, total_pages)
    st.session_state.card_page = max(1, st.session_state.card_page)

    nav_col1, nav_col2, nav_col3 = st.columns([1, 2, 1])
    with nav_col1:
        if st.button("← Precedente", disabled=st.session_state.card_page <= 1):
            st.session_state.card_page -= 1
            st.rerun()
    with nav_col2:
        st.markdown(
            f"<div style='text-align:center;padding-top:0.4rem;'>"
            f"Pagina {st.session_state.card_page} di {total_pages} "
            f"({len(listings)} annunci)</div>",
            unsafe_allow_html=True,
        )
    with nav_col3:
        if st.button("Successiva →", disabled=st.session_state.card_page >= total_pages):
            st.session_state.card_page += 1
            st.rerun()

    start = (st.session_state.card_page - 1) * cards_per_page
    page_items = listings[start : start + cards_per_page]

    for item in page_items:
        with st.container(border=True):
            cols = st.columns([1, 4])
            with cols[0]:
                if item.image_url:
                    st.image(item.image_url, use_container_width=True)
                else:
                    st.caption("Nessuna immagine")
            with cols[1]:
                st.markdown(f"### {item.title}")
                st.write(f"Fonte: **{item.source}**")
                st.write(f"Prezzo: **{format_price(item.price, item.currency)}**")
                if item.location:
                    st.write(f"Luogo: {item.location}")
                if item.year:
                    st.write(f"Anno: {item.year}")
                if item.mileage:
                    st.write(f"Km: {item.mileage:,}".replace(",", "."))
                if item.published_at:
                    st.caption(f"Pubblicato: {item.published_at}")
                if item.url:
                    st.link_button("Apri annuncio originale", item.url)
