import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Order Tracking", "📦")
st.title("Track an order")
st.caption("Your order details are shown only when both verification fields match.")
with st.container(border=True):
    st.markdown("**Before you continue**")
    st.write("Use the order reference and verification code from your order confirmation. For your security, the page gives the same error for an unknown order and an incorrect code.")
with st.form("order_lookup"):
    order_id = st.text_input("Order reference", placeholder="Enter your order reference", max_chars=40, autocomplete="off")
    verification_code = st.text_input("Verification code", type="password", max_chars=12, autocomplete="off")
    submitted = st.form_submit_button("Verify and view order", type="primary", use_container_width=True)
if submitted:
    if not order_id.strip() or not verification_code.strip():
        st.error("Enter both fields to continue.")
    else:
        with st.spinner("Verifying order securely…"):
            order, error = api_request("GET", f"/orders/{order_id.strip()}", headers={"X-Order-Verification": verification_code})
        if error:
            st.error(error)
        else:
            st.success("Order verified", icon="✅")
            st.subheader(order["item_name"])
            st.caption(f"Order {order['order_id']} · Placed {order['order_date']}")
            left, right = st.columns(2)
            left.metric("Order status", order["order_status"].replace("_", " ").title())
            right.metric("Delivery status", order["delivery_status"].replace("_", " ").title())
