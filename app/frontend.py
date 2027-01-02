import os
from typing import Any

import requests
import streamlit as st

DEFAULT_API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


@st.cache_data(ttl=15, show_spinner=False)
def get_api_health(api_base: str) -> dict[str, Any] | None:
    try:
        response = requests.get(f"{api_base.rstrip('/')}/health", timeout=2)
        response.raise_for_status()
        health = response.json()
        return health if isinstance(health, dict) else None
    except (requests.RequestException, ValueError):
        return None


def api_request(method: str, path: str, **kwargs) -> tuple[dict[str, Any] | list | None, str | None]:
    url = f"{st.session_state.get('api_url', DEFAULT_API).rstrip('/')}{path}"
    headers = kwargs.pop("headers", {})
    token = st.session_state.get("admin_token", "")
    if token and (path.startswith("/admin/") or path == "/tickets" or path.startswith("/tickets/")):
        headers["X-Admin-Token"] = token
    try:
        response = requests.request(method, url, timeout=15, headers=headers, **kwargs)
        if response.ok:
            try:
                return response.json(), None
            except ValueError:
                return None, "The support service returned an unexpected response. Please try again."
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        return None, f"API returned {response.status_code}: {detail}"
    except requests.RequestException as exc:
        return None, f"Backend unavailable. Start FastAPI at {st.session_state.get('api_url', DEFAULT_API)}. Details: {exc}"


def apply_shell(title: str, icon: str) -> None:
    st.set_page_config(page_title=f"{title} | Naya Support", page_icon=icon, layout="wide")
    st.markdown("""
    <style>
      :root { color-scheme: light; }
    .block-container { max-width: 1240px; padding: 2rem 2rem 3rem; }
    [data-testid="stSidebar"] { background: #f4f7fb; border-right: 1px solid #e5eaf1; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #64748b; }
    .hero { padding: clamp(1.5rem,4vw,2.6rem); border-radius: 24px; color: white; background: radial-gradient(circle at 90% 15%,#4c91ba 0,transparent 28%),linear-gradient(115deg,#102b49,#225b7c); margin: .4rem 0 1.4rem; box-shadow: 0 18px 42px #173a5725; }
    .hero h1 { margin: 0 0 .65rem; color: white; letter-spacing: -.035em; font-size: clamp(2rem,4vw,3rem); }
    .hero p { margin: 0; max-width: 720px; color: #e4eff7; font-size: 1.05rem; line-height: 1.65; }
    div[data-testid="stMetric"] { background:#fff; border:1px solid #e6ebf2; padding: 1rem 1.1rem; border-radius: 16px; box-shadow: 0 3px 12px #172b4308; }
    div[data-testid="stMetric"] label { color:#64748b; }
    div[data-testid="stButton"] button, div[data-testid="stFormSubmitButton"] button { border-radius: 10px; font-weight: 600; }
    div[data-testid="stDataFrame"] { border: 1px solid #e6ebf2; border-radius: 12px; overflow: hidden; }
    .hint { color:#53657c; font-size:.92rem; }
    @media (max-width: 640px) { .block-container { padding: 1.2rem 1rem 2rem; } }
    </style>
    """, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("## 🛍️ Naya Support")
        st.caption("Customer service workspace")
        st.page_link("Home.py", label="Overview", icon="🏠")
        st.page_link("pages/1_Chat.py", label="Customer chat", icon="💬")
        st.page_link("pages/2_Order_Tracking.py", label="Order tracking", icon="📦")
        st.page_link("pages/3_Admin_Dashboard.py", label="Operations", icon="📊")
        st.page_link("pages/4_Support_Tickets.py", label="Support queue", icon="🎫")
        st.divider()
        st.text_input("FastAPI address", value=st.session_state.get("api_url", DEFAULT_API), key="api_url")
        health = get_api_health(st.session_state["api_url"])
        if health:
            st.success(f"API online · model {health.get('active_model_version', 'unknown')}", icon="✅")
        else:
            st.warning("API not connected", icon="⚠️")
        with st.expander("Admin access", expanded=False):
            st.caption("Token is sent only to protected operations endpoints.")
            st.text_input("Admin token", type="password", key="admin_token")
        st.caption("Demo environment · Do not enter real customer information")
