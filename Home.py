import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Home", "🛍️")
st.markdown("<div class='hero'><h1>Customer care, made clearer.</h1><p>Ask about store policies, track demo orders securely, or send a complex issue to a human.</p></div>", unsafe_allow_html=True)
health, error = api_request("GET", "/health")
if error:
    st.warning(error)
else:
    st.success(f"Backend online · retrieval mode: {health.get('vector_mode', 'starting')}")

left, right = st.columns(2)
with left:
    st.subheader("💬 Chat with support")
    st.write("Policy questions are answered from approved store documents. Order lookups require a reference and verification code.")
    st.page_link("pages/1_Chat.py", label="Open customer chat", icon="💬")
with right:
    st.subheader("📦 Track an order")
    st.write("Synthetic order records require a matching verification code. Unknown orders are never guessed.")
    st.page_link("pages/2_Order_Tracking.py", label="Open order tracking", icon="📦")

st.divider()
st.subheader("How the assistant works")
a, b, c = st.columns(3)
a.info("**Understand**\n\nIntent + sentiment models help route the request.")
b.info("**Find evidence**\n\nApproved policy passages are retrieved and shown with the answer.")
c.info("**Escalate safely**\n\nPayments, damaged items, sensitive details, and uncertain requests go to a human queue.")
st.caption("Demo mode may return retrieved policy excerpts instead of generated prose. Add an API key in .env to enable the optional LLM provider.")
