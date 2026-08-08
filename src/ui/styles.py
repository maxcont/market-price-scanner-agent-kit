import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* Barra ricerca principale */
        div[data-testid="stForm"] {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 12px;
            padding: 0.75rem 1rem 1rem;
            background: rgba(255,255,255,0.03);
            margin-bottom: 1rem;
        }
        /* Metriche più compatte */
        div[data-testid="stMetric"] {
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 10px;
            padding: 0.5rem 0.75rem;
        }
        div[data-testid="stMetric"] label {
            font-size: 0.75rem !important;
        }
        /* Sidebar meno affollata */
        section[data-testid="stSidebar"] .stExpander {
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 8px;
        }
        /* Deal cards */
        .deal-card {
            background: rgba(77,163,255,0.08);
            border: 1px solid rgba(77,163,255,0.2);
            border-radius: 10px;
            padding: 0.75rem 1rem;
            min-height: 6rem;
        }
        h1 { font-size: 1.75rem !important; margin-bottom: 0.25rem !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
