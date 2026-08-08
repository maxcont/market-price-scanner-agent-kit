from __future__ import annotations

import streamlit as st

from src.models.listing import Listing
from src.services.subito_filters import (
    SORT_OPTIONS,
    fetch_categories,
    fetch_filter_definitions,
    fetch_regions,
    fetch_values,
)
from src.services.subito_service import search_subito
from src.services.vinted_service import search_vinted
from src.ui.category_profile import infer_profile
from src.ui.dashboard import render_analytics_dashboard
from src.ui.styles import inject_custom_css


st.set_page_config(
    page_title="Market Price Scanner",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_custom_css()


@st.cache_data(ttl=3600, show_spinner=False)
def _load_subito_categories() -> list[dict[str, str]]:
    try:
        return fetch_categories()
    except Exception:
        return [{"key": "3", "label": "Moto e Scooter"}]


@st.cache_data(ttl=3600, show_spinner=False)
def _load_subito_regions() -> list[dict[str, str]]:
    try:
        return fetch_regions()
    except Exception:
        return [{"key": "15", "label": "Campania"}]


def _subito_category_filters(category_key: str) -> dict:
    extra_params: dict[str, str] = {}
    brand_key: str | None = None

    try:
        filter_defs = fetch_filter_definitions(category_key)
    except Exception:
        return extra_params

    list_filters = sorted(
        [
            f
            for f in filter_defs
            if f.get("type") == "list"
            and f.get("datasource")
            and f.get("query_string")
            and f.get("query_string") not in ("c", "t", "advt")
        ],
        key=lambda f: (1 if "{/bike/brand}" in (f.get("datasource") or "") else 0, f.get("label", "")),
    )

    for filt in list_filters[:5]:
        qs = filt["query_string"]
        ds = filt["datasource"]
        label = filt.get("label") or qs

        if "{/bike/brand}" in ds:
            if not brand_key:
                continue
            ds = ds.replace("{/bike/brand}", brand_key)

        try:
            options = fetch_values(ds)
        except Exception:
            continue
        if not options:
            continue

        keys = [""] + [o["key"] for o in options]
        choice = st.selectbox(
            label,
            options=keys,
            format_func=lambda k, opts=options: "—"
            if not k
            else next((o["label"] for o in opts if o["key"] == k), k),
        )
        if choice:
            extra_params[qs] = choice
            if qs == "bb":
                brand_key = choice

    return extra_params


# —— Sidebar: solo impostazioni, senza pulsante Cerca ——
with st.sidebar:
    st.markdown("### ⚙️ Impostazioni")

    source = st.selectbox("Sorgente", ["Subito", "Vinted", "Entrambe"], key="src")
    limit = st.slider("Risultati max", 10, 200, 60, 10, key="limit")

    subito_opts: dict | None = None
    category_profile = {"kind": "generic", "has_mileage": False, "has_year": False, "show_km_weights": False}

    if source in ("Subito", "Entrambe"):
        categories = _load_subito_categories()
        cat_labels = {c["key"]: c["label"] for c in categories}
        category_options = [""] + [c["key"] for c in categories]

        category_key = st.selectbox(
            "Categoria",
            options=category_options,
            index=0,
            format_func=lambda k: "🔎 Tutte le categorie" if k == "" else cat_labels.get(k, k),
            key="subito_cat",
        )

        if category_key:
            try:
                filter_defs = fetch_filter_definitions(category_key)
            except Exception:
                filter_defs = []
            category_profile = infer_profile(category_key, filter_defs)
        else:
            category_profile = {
                "kind": "generic",
                "has_mileage": True,
                "has_year": True,
                "show_km_weights": True,
            }

        regions = _load_subito_regions()
        region_labels = {r["key"]: r["label"] for r in regions}
        region_options = [""] + [r["key"] for r in regions]

        region_key = st.selectbox(
            "Regione",
            options=region_options,
            index=region_options.index("15") if "15" in region_options else 0,
            format_func=lambda k: "🇮🇹 Tutta Italia" if k == "" else region_labels.get(k, k),
            key="subito_reg",
        )

        sort_key = st.selectbox(
            "Ordinamento",
            options=[s[0] for s in SORT_OPTIONS],
            format_func=lambda k: dict(SORT_OPTIONS)[k],
            key="subito_sort",
        )

        with st.expander("Opzioni Subito", expanded=False):
            title_only = st.checkbox("Solo nel titolo", key="qso")
            shipping = st.checkbox("Spedizione disponibile", key="shp")
            urgent = st.checkbox("Solo urgenti", key="urg")
            extra_params = _subito_category_filters(category_key) if category_key else {}

        subito_opts = {
            "category": category_key or None,
            "region": region_key or None,
            "sort": sort_key,
            "title_only": title_only,
            "shipping": shipping,
            "urgent": urgent,
            "extra_params": extra_params or None,
        }

    with st.expander("Pesi indice convenienza", expanded=False):
        weight_price = st.slider("Prezzo", 1, 10, 5, key="w_price")
        if category_profile.get("show_km_weights"):
            weight_km = st.slider("Km", 0, 10, 3, key="w_km")
            weight_age = st.slider("Anno", 0, 10, 2, key="w_age")
        else:
            weight_km = 0
            weight_age = 0
            st.caption("Km/anno non usati per questa categoria.")

    st.session_state.category_profile = category_profile

# —— Main: ricerca in alto ——
st.title("Market Price Scanner")
st.caption("Confronta prezzi su Subito e Vinted · grafici e indice di convenienza")

with st.form("search_bar", border=False):
    row = st.columns([6, 1])
    with row[0]:
        query = st.text_input(
            "Cerca",
            placeholder="es. beverly 300, mt-09, iphone 15…",
            label_visibility="collapsed",
            value=st.session_state.get("search_query", ""),
        )
    with row[1]:
        search_button = st.form_submit_button("🔍 Cerca", type="primary", use_container_width=True)


def _run_search(q: str) -> tuple[list[Listing], list[str]]:
    listings: list[Listing] = []
    errors: list[str] = []

    if source in ("Subito", "Entrambe") and subito_opts:
        try:
            listings.extend(
                search_subito(
                    query=q,
                    limit=limit,
                    region=subito_opts.get("region"),
                    category=subito_opts["category"],
                    sort=subito_opts["sort"],
                    title_only=subito_opts["title_only"],
                    shipping=subito_opts["shipping"],
                    urgent=subito_opts["urgent"],
                    extra_params=subito_opts["extra_params"],
                )
            )
        except Exception as exc:
            errors.append(f"Subito: {exc}")

    if source in ("Vinted", "Entrambe"):
        try:
            listings.extend(search_vinted(query=q, limit=limit))
        except Exception as exc:
            errors.append(f"Vinted: {exc}")

    return listings, errors


if search_button:
    if not query.strip():
        st.warning("Inserisci cosa vuoi cercare.")
        st.stop()

    with st.spinner("Ricerca in corso…"):
        listings, errors = _run_search(query.strip())

    for err in errors:
        st.warning(f"Errore · {err}")

    if not listings:
        st.error("Nessun risultato.") if errors else st.info("Nessun annuncio per questa query.")
        st.stop()

    st.session_state.listings = listings
    st.session_state.search_query = query.strip()
    st.session_state.weight_price = weight_price
    st.session_state.weight_km = weight_km
    st.session_state.weight_age = weight_age

if st.session_state.get("listings"):
    profile = st.session_state.get("category_profile", {"kind": "generic"})
    n = len(st.session_state.listings)
    q = st.session_state.get("search_query", "")

    st.markdown(
        f'<p style="color:#6eb5ff;margin:0 0 1rem;">'
        f'<strong>{n}</strong> annunci · «{q}»</p>',
        unsafe_allow_html=True,
    )

    filtered_df = render_analytics_dashboard(
        st.session_state.listings,
        profile=profile,
        weight_price=st.session_state.get("weight_price", 5),
        weight_km=st.session_state.get("weight_km", 3),
        weight_age=st.session_state.get("weight_age", 2),
    )

    if not filtered_df.empty:
        st.download_button(
            "⬇️ Scarica CSV",
            filtered_df.drop(columns=["search_text"], errors="ignore").to_csv(index=False).encode("utf-8"),
            file_name="market_price_analysis.csv",
            mime="text/csv",
        )

elif not search_button and "listings" not in st.session_state:
    st.info("Scrivi la ricerca sopra e premi **Cerca** (o Invio).")
    st.markdown(
        """
        **Suggerimenti**
        - Sidebar: categoria, regione e opzioni Subito
        - Dopo la ricerca: filtri leggeri + grafici compatti
        - Per moto/auto: km, anno e fasce prezzo dinamiche
        """
    )
