import streamlit as st
from app.frontend import apply_shell

apply_shell("Home", "🛍️")
st.markdown("<div class='hero'><h1>Support that feels simple.</h1><p>Get clear answers from store policies, check an order privately, or connect an issue with the support team. Choose a starting point below.</p></div>", unsafe_allow_html=True)

st.subheader("What do you need help with?")
left, right = st.columns(2, gap="large")
with left, st.container(border=True):
    st.markdown("### 💬 Ask a question")
    st.write("Get help with delivery, returns, refunds, and cancellations. If your request is unclear, the assistant will ask a follow-up question.")
    st.page_link("pages/1_Chat.py", label="Start a conversation", icon="➡️", use_container_width=True)
with right, st.container(border=True):
    st.markdown("### 📦 Check an order")
    st.write("View an order only after its reference and separate verification code are both validated.")
    st.page_link("pages/2_Order_Tracking.py", label="Open secure tracking", icon="➡️", use_container_width=True)

st.divider()
st.subheader("Designed for safe, grounded support")
a, b, c = st.columns(3, gap="medium")
with a, st.container(border=True):
    st.markdown("#### 01 · Understand")
    st.write("Language and intent signals help direct each request to the right flow.")
with b, st.container(border=True):
    st.markdown("#### 02 · Answer with evidence")
    st.write("Policy responses use approved store documents and show their sources when available.")
with c, st.container(border=True):
    st.markdown("#### 03 · Hand off when needed")
    st.write("Sensitive, high-risk, or unresolved cases can be routed to a human support queue.")

st.caption("Demo environment uses synthetic order data. Do not enter real personal, payment, or account credentials.")
