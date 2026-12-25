import os
from typing import Any

import requests
import streamlit as st

DEFAULT_API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def api_request(method: str, path: str, **kwargs) -> tuple[dict[str, Any] | list | None, str | None]:
    url = f"{st.session_state.get('api_url', DEFAULT_API).rstrip('/')}{path}"
    headers = kwargs.pop("headers", {})
    token = st.session_state.get("admin_token", "")
    if token:
        headers["X-Admin-Token"] = token
    try:
        response = requests.request(method, url, timeout=15, headers=headers, **kwargs)
        if response.ok:
            return response.json(), None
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
      .block-container { max-width: 1180px; padding-top: 1.8rem; }
      [data-testid="stSidebar"] { background: linear-gradient(180deg,#f1f5ff 0%,#f8fafc 100%); }
      .hero { padding: 1.6rem 1.8rem; border-radius: 20px; color: white; background: linear-gradient(115deg,#183b65,#3478a8); margin-bottom: 1.2rem; }
      .hero h1 { margin: 0 0 .4rem 0; color: white; }
      .hero p { margin: 0; opacity: .9; }
      div[data-testid="stMetric"] { background:#fff; border:1px solid #e8edf4; padding: 1rem; border-radius: 14px; }
      .hint { color:#53657c; font-size:.92rem; }
    </style>
    """, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("## 🛍️ Naya Support")
        st.caption("AI-assisted help for Pakistani online stores")
        st.text_input("FastAPI address", value=st.session_state.get("api_url", DEFAULT_API), key="api_url")
        with st.expander("Admin access", expanded=False):
            st.text_input("Admin token (optional)", type="password", key="admin_token")
        st.divider()
        st.caption("Demo orders: ORD-1001 / code 2471 · ORD-1003 / code 4916")
        st.caption("Synthetic examples only — no real customer data")
