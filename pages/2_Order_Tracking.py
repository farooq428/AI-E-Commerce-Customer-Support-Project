import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Order Tracking", "📦")
st.title("Secure order tracking")
st.write("Provide the order reference and its separate verification code. A mismatched pair does not reveal order records.")
with st.form("order_lookup"):
    order_id = st.text_input("Order reference", placeholder="ORD-1001")
    verification_code = st.text_input("Verification code", type="password", max_chars=12)
    submitted = st.form_submit_button("Check order", type="primary")
if submitted:
    if not order_id.strip() or not verification_code.strip():
        st.error("Enter both the order reference and verification code.")
    else:
        order, error = api_request("GET", f"/orders/{order_id.strip()}", headers={"X-Order-Verification": verification_code})
        if error:
            st.error(error)
        else:
            st.success("Verified order")
            left, right = st.columns(2)
            left.metric("Order ID", order["order_id"])
            left.metric("Order status", order["order_status"].replace("_", " ").title())
            right.metric("Item", order["item_name"])
            right.metric("Delivery status", order["delivery_status"].title())
            st.caption(f"Order date: {order['order_date']}")
