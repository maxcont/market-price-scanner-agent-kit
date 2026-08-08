from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.models.listing import Listing
from src.services.convenience_index import add_convenience_index
from src.ui.components import listings_to_dataframe
from src.ui.price_bins import dynamic_price_bins


def _prepare_dataframe(listings: list[Listing]) -> pd.DataFrame:
    df = listings_to_dataframe(listings)
    if df.empty:
        return df
    df["search_text"] = (
        df["title"].fillna("").astype(str)
        + " "
        + df["location"].fillna("").astype(str)
        + " "
        + df["region"].fillna("").astype(str)
    ).str.lower()
    return df


def _apply_filters(df: pd.DataFrame, profile: dict) -> pd.DataFrame:
    if df.empty:
        return df

    filtered = df.copy()
    is_vehicle = profile.get("kind") == "vehicle"
    has_year_data = filtered["year"].notna().any()
    has_km_data = filtered["mileage"].notna().any()
    has_price_data = filtered["price"].notna().any()

    text_filter = ""
    sort_by = "convenience_index"
    year_range = None
    max_km = None
    price_range = None
    source_filter = list(filtered["source"].dropna().unique())

    st.markdown("##### Affina risultati")

    main_cols = st.columns([2, 1, 1] if is_vehicle and has_year_data else [3, 1])
    col_idx = 0

    with main_cols[col_idx]:
        text_filter = st.text_input(
            "Titolo, città o regione",
            placeholder="es. abs, napoli, lazio…",
            key="dash_text_filter",
        )
    col_idx += 1

    if is_vehicle and has_year_data and col_idx < len(main_cols):
        with main_cols[col_idx]:
            y_min = int(filtered["year"].min())
            y_max = int(filtered["year"].max())
            year_range = st.slider(
                "Anno",
                y_min,
                y_max,
                (y_min, y_max),
                key="dash_year_range",
            )
        col_idx += 1

    with main_cols[col_idx]:
        sort_options = ["convenience_index", "price", "title"]
        if has_km_data:
            sort_options.insert(2, "mileage")
        if has_year_data:
            sort_options.insert(3 if has_km_data else 2, "year")
        sort_by = st.selectbox(
            "Ordina",
            options=sort_options,
            format_func=lambda x: {
                "convenience_index": "Convenienza ↑",
                "price": "Prezzo ↑",
                "mileage": "Km ↑",
                "year": "Anno ↓",
                "title": "Titolo A-Z",
            }.get(x, x),
            key="dash_sort",
        )

    if is_vehicle and has_km_data:
        max_km_val = int(filtered["mileage"].max())
        max_km = st.slider(
            "Km massimi",
            0,
            max(max_km_val, 1000),
            max_km_val,
            step=500,
            key="dash_max_km",
        )

    with st.expander("Filtri avanzati", expanded=False):
        if has_price_data:
            use_price_filter = st.checkbox(
                "Limita fascia di prezzo",
                value=False,
                key="dash_use_price",
            )
            if use_price_filter:
                p_min_val = int(filtered["price"].min())
                p_max_val = int(filtered["price"].max())
                step = max(50, (p_max_val - p_min_val) // 20) if p_max_val > p_min_val else 50
                price_range = st.slider(
                    "Prezzo (€)",
                    p_min_val,
                    p_max_val,
                    (p_min_val, p_max_val),
                    step=step,
                    key="dash_price_range",
                )
        source_filter = st.multiselect(
            "Fonte",
            options=sorted(filtered["source"].dropna().unique()),
            default=list(filtered["source"].dropna().unique()),
            key="dash_source",
        )

    if text_filter:
        mask = filtered["search_text"].str.contains(text_filter.lower(), na=False)
        filtered = filtered[mask]

    if year_range and filtered["year"].notna().any():
        filtered = filtered[
            filtered["year"].between(year_range[0], year_range[1]) | filtered["year"].isna()
        ]

    if max_km is not None and filtered["mileage"].notna().any():
        filtered = filtered[
            filtered["mileage"].le(max_km) | filtered["mileage"].isna()
        ]

    if price_range and filtered["price"].notna().any():
        filtered = filtered[
            filtered["price"].between(price_range[0], price_range[1])
            | filtered["price"].isna()
        ]

    if source_filter:
        filtered = filtered[filtered["source"].isin(source_filter)]

    ascending = sort_by != "year"
    if sort_by == "convenience_index":
        ascending = True
    elif sort_by == "year":
        ascending = False

    if sort_by in filtered.columns:
        filtered = filtered.sort_values(
            by=sort_by,
            ascending=ascending,
            na_position="last",
        )

    return filtered.reset_index(drop=True)


def _render_kpis(df: pd.DataFrame, profile: dict) -> None:
    priced = df["price"].dropna()
    kms = df["mileage"].dropna()
    years = df["year"].dropna()
    show_vehicle = profile.get("kind") == "vehicle"

    metrics: list[tuple[str, str]] = [("Annunci", str(len(df)))]
    if not priced.empty:
        metrics.append(("Prezzo medio", f"€{priced.mean():,.0f}".replace(",", ".")))
        metrics.append(("Prezzo mediano", f"€{priced.median():,.0f}".replace(",", ".")))
        metrics.append(("Prezzo min", f"€{priced.min():,.0f}".replace(",", ".")))
    if show_vehicle and not kms.empty:
        metrics.append(("Km medi", f"{kms.mean():,.0f}".replace(",", ".")))
    if show_vehicle and not years.empty:
        metrics.append(("Anno medio", f"{years.mean():.0f}"))

    cols = st.columns(len(metrics))
    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)


CHART_HEIGHT_COMPACT = 220
CHART_HEIGHT_LARGE = 480


def _chart_layout(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=dict(l=32, r=12, t=28, b=32),
        font=dict(color="#e0e0e0", size=11),
        legend=dict(font=dict(size=10)),
    )
    return fig


def _show_chart(fig: go.Figure, chart_id: str, height: int) -> None:
    st.plotly_chart(
        _chart_layout(fig, height),
        use_container_width=True,
        key=f"chart_{chart_id}_{height}",
    )


def _render_charts(df: pd.DataFrame, profile: dict) -> None:
    priced = df.dropna(subset=["price"])
    if priced.empty:
        st.info("Nessun annuncio con prezzo per i grafici.")
        return

    st.markdown("##### Analisi grafiche")
    chart_size = st.radio(
        "Dimensione grafici",
        options=["Compatti", "Grandi"],
        horizontal=True,
        key="chart_size_mode",
        help="Compatti: panoramica rapida in griglia. Grandi: dettaglio a schermo intero.",
    )
    height = CHART_HEIGHT_LARGE if chart_size == "Grandi" else CHART_HEIGHT_COMPACT
    use_grid = chart_size == "Compatti"

    charts: list[tuple[str, go.Figure | None]] = []

    hist_df = priced.copy()
    hist_df["fascia"] = dynamic_price_bins(hist_df["price"])
    counts = hist_df["fascia"].value_counts().sort_index()
    fig_hist = px.bar(
        x=counts.index.astype(str),
        y=counts.values,
        labels={"x": "Fascia", "y": "N."},
    )
    fig_hist.update_traces(marker_color="#4da3ff")
    charts.append(("Distribuzione prezzi", fig_hist))

    year_df = priced.dropna(subset=["year"])
    if len(year_df) >= 2:
        fig_year = px.scatter(
            year_df,
            x="year",
            y="price",
            hover_data=["title", "location"],
            labels={"year": "Anno", "price": "€"},
            opacity=0.75,
        )
        fig_year.update_traces(marker=dict(color="#4da3ff", size=7))
        charts.append(("Prezzo vs anno", fig_year))

    scatter_df = priced.dropna(subset=["mileage"])
    if profile.get("kind") == "vehicle" and len(scatter_df) >= 2:
        fig_km = px.scatter(
            scatter_df,
            x="mileage",
            y="price",
            hover_data=["title", "year", "location"],
            labels={"mileage": "Km", "price": "€"},
            opacity=0.7,
        )
        fig_km.update_traces(marker=dict(color="#4da3ff", size=7))
        charts.append(("Prezzo vs km", fig_km))

    km_only = df.dropna(subset=["mileage"])
    if profile.get("kind") == "vehicle" and len(km_only) >= 2:
        fig_km_hist = px.histogram(
            km_only,
            x="mileage",
            nbins=min(15, max(5, len(km_only) // 3)),
            labels={"mileage": "Km", "count": "N."},
        )
        fig_km_hist.update_traces(marker_color="#7b68ee")
        charts.append(("Distribuzione km", fig_km_hist))

    year_only = df.dropna(subset=["year"])
    if profile.get("kind") == "vehicle" and len(year_only) >= 2:
        fig_y_hist = px.histogram(year_only, x="year", labels={"year": "Anno", "count": "N."})
        fig_y_hist.update_traces(marker_color="#7b68ee")
        charts.append(("Distribuzione anni", fig_y_hist))

    region_df = priced.dropna(subset=["region"])
    if len(region_df) >= 2 and region_df["region"].nunique() >= 2:
        by_region = (
            region_df.groupby("region", as_index=False)
            .agg(prezzo_medio=("price", "mean"), annunci=("price", "count"))
            .sort_values("prezzo_medio")
        )
        fig_region = px.bar(
            by_region,
            x="prezzo_medio",
            y="region",
            orientation="h",
            hover_data=["annunci"],
            labels={"prezzo_medio": "€ medio", "region": "Regione", "annunci": "N. annunci"},
        )
        fig_region.update_traces(marker_color="#50c878")
        charts.append(("Prezzo medio per regione", fig_region))

    if df["source"].nunique() > 1:
        by_source = (
            priced.groupby("source", as_index=False)
            .agg(annunci=("price", "count"), prezzo_medio=("price", "mean"))
            .sort_values("prezzo_medio")
        )
        fig_src = px.bar(
            by_source,
            x="source",
            y="prezzo_medio",
            text="annunci",
            labels={"source": "Fonte", "prezzo_medio": "€ medio"},
        )
        fig_src.update_traces(marker_color="#f4a460", textposition="outside")
        charts.append(("Confronto fonti", fig_src))

    if not charts:
        st.caption("Dati insufficienti per i grafici.")
        return

    if use_grid:
        cols_per_row = 3
        for i in range(0, len(charts), cols_per_row):
            cols = st.columns(cols_per_row)
            for j, (title, fig) in enumerate(charts[i : i + cols_per_row]):
                with cols[j]:
                    with st.expander(title, expanded=True):
                        if fig is not None:
                            _show_chart(fig, f"{title}_{i}_{j}", height)
    else:
        for idx, (title, fig) in enumerate(charts):
            with st.expander(title, expanded=(idx < 2)):
                if fig is not None:
                    _show_chart(fig, f"{title}_{idx}", height)


def _render_top_deals(df: pd.DataFrame, n: int = 3) -> None:
    deals = df.dropna(subset=["convenience_index"]).nsmallest(n, "convenience_index")
    if deals.empty:
        return

    st.markdown("##### Migliori occasioni")
    cols = st.columns(n)
    medals = ["🥇", "🥈", "🥉"]
    for i, (_, row) in enumerate(deals.iterrows()):
        with cols[i]:
            km_txt = f"{row['mileage']:,.0f} km".replace(",", ".") if pd.notna(row.get("mileage")) else "—"
            year_txt = int(row["year"]) if pd.notna(row.get("year")) else "—"
            loc = row.get("location") or "—"
            reg = row.get("region") or ""
            place = f"{loc} ({reg})" if reg and reg != loc else loc
            price_txt = f"€{row['price']:,.0f}".replace(",", ".") if pd.notna(row.get("price")) else "—"
            cond = row.get("condition") or "—"
            seller = row.get("seller_type") or "—"
            st.markdown(
                f'<div class="deal-card">'
                f"<strong>{medals[i]} {price_txt}</strong><br>"
                f"{cond} · {seller}<br>"
                f"{year_txt} · {km_txt} · {place}<br>"
                f"Indice <strong>{row['convenience_index']:.2f}</strong></div>",
                unsafe_allow_html=True,
            )
            if row.get("url"):
                st.link_button("Vedi annuncio →", row["url"], use_container_width=True)


def _render_table(df: pd.DataFrame) -> None:
    display = df.copy()
    cols = [
        "title",
        "price",
        "condition",
        "seller_type",
        "year",
        "mileage",
        "convenience_index",
        "region",
        "location",
        "source",
        "url",
    ]
    cols = [c for c in cols if c in display.columns]
    display = display[cols].rename(
        columns={
            "title": "Titolo",
            "year": "Anno",
            "mileage": "Km",
            "price": "Prezzo",
            "convenience_index": "Indice",
            "condition": "Condizione",
            "seller_type": "Inserzionista",
            "region": "Regione",
            "location": "Città",
            "source": "Fonte",
            "url": "Link",
        }
    )

    st.markdown("##### Tabella annunci")
    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Link": st.column_config.LinkColumn("Link", display_text="Apri"),
            "Prezzo": st.column_config.NumberColumn("Prezzo", format="€%.0f"),
            "Km": st.column_config.NumberColumn("Km", format="%d"),
            "Indice": st.column_config.NumberColumn("Indice", format="%.2f"),
        },
    )


def render_analytics_dashboard(
    listings: list[Listing],
    profile: dict | None = None,
    weight_price: float = 5.0,
    weight_km: float = 3.0,
    weight_age: float = 2.0,
) -> pd.DataFrame:
    """Dashboard analitica completa; ritorna il DataFrame filtrato."""
    df = _prepare_dataframe(listings)
    if df.empty:
        st.warning("Nessun dato da analizzare.")
        return df

    prof = profile or {"kind": "generic"}
    df = add_convenience_index(df, weight_price, weight_km, weight_age)
    filtered = _apply_filters(df, prof)

    _render_kpis(filtered, prof)
    _render_charts(filtered, prof)
    _render_top_deals(filtered)
    _render_table(filtered)

    return filtered
