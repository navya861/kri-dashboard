"""
utils/theme.py
Lightweight dark/light mode via injected CSS variables. Streamlit doesn't
support runtime theme switching natively, so we toggle a CSS class on the
app container and drive colors off custom properties.
"""

from __future__ import annotations

import streamlit as st

_LIGHT_VARS = """
    --bg-color: #FFFFFF;
    --card-bg: #F7F9FC;
    --text-color: #1A1D29;
    --muted-text: #6B7280;
    --border-color: #E5E7EB;
"""

_DARK_VARS = """
    --bg-color: #0E1117;
    --card-bg: #1A1D29;
    --text-color: #F2F4F8;
    --muted-text: #9CA3AF;
    --border-color: #2D3140;
"""


def inject_theme_css() -> None:
    """Inject the CSS variables + component styling for the current theme."""
    is_dark = st.session_state.get("dark_mode", True)
    variables = _DARK_VARS if is_dark else _LIGHT_VARS

    st.markdown(
        f"""
        <style>
        :root {{
            {variables}
        }}
        .stApp {{
            background-color: var(--bg-color);
            color: var(--text-color);
        }}
        .kpi-card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1rem 1.25rem;
            text-align: left;
        }}
        .kpi-card .kpi-label {{
            font-size: 0.8rem;
            color: var(--muted-text);
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        .kpi-card .kpi-value {{
            font-size: 1.9rem;
            font-weight: 700;
            margin-top: 0.15rem;
        }}
        .status-badge {{
            display: inline-block;
            padding: 0.15rem 0.6rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            color: #111;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def theme_toggle_control() -> None:
    """Sidebar control to flip between dark and light mode."""
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = True

    st.session_state.dark_mode = st.sidebar.toggle(
        "🌙 Dark mode", value=st.session_state.dark_mode
    )
