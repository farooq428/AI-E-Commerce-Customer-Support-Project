import pandas as pd
import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Support Tickets", "🎫")
st.title("Human support queue")
st.caption("Ticket access is restricted when ADMIN_TOKEN is set in the backend environment.")
if st.button("Refresh tickets"):
    st.rerun()
result, error = api_request("GET", "/tickets", params={"limit": 200})
if error:
    st.error(error)
    st.info("If ADMIN_TOKEN is configured, enter it in the sidebar's Admin access field.")
elif not result["tickets"]:
    st.info("No support tickets yet. Escalated customer conversations will appear here.")
else:
    st.dataframe(pd.DataFrame(result["tickets"]), use_container_width=True, hide_index=True)
    st.subheader("Update ticket status")
    choices = [ticket["ticket_id"] for ticket in result["tickets"]]
    with st.form("update_ticket"):
        ticket_id = st.selectbox("Ticket", choices)
        status = st.selectbox("Status", ["open", "in_progress", "resolved"])
        submit = st.form_submit_button("Save status", type="primary")
    if submit:
        updated, update_error = api_request("PATCH", f"/tickets/{ticket_id}", json={"status": status})
        if update_error:
            st.error(update_error)
        else:
            st.success(f"{updated['ticket_id']} updated to {updated['status']}.")
