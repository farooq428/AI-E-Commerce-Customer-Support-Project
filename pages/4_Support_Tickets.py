import pandas as pd
import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Support Tickets", "🎫")
st.title("Human support queue")
st.caption("Review escalated requests and keep ticket status up to date.")
notice = st.session_state.pop("ticket_notice", None)
if notice:
    st.success(notice)
if st.button("Refresh queue", icon="🔄"):
    st.rerun()
result, error = api_request("GET", "/tickets", params={"limit": 200})
if error:
    st.error("Could not load the support queue.")
    st.info("Check that the API is online and that your admin token is valid in the sidebar.")
elif not result["tickets"]:
    st.info("The queue is clear. Escalated customer conversations will appear here.", icon="✅")
else:
    tickets = result["tickets"]
    counts = {status: sum(ticket["status"] == status for ticket in tickets) for status in ("open", "in_progress", "resolved")}
    a, b, c = st.columns(3)
    a.metric("Open", counts["open"])
    b.metric("In progress", counts["in_progress"])
    c.metric("Resolved", counts["resolved"])

    filter_left, filter_right = st.columns([1, 2])
    with filter_left:
        status_filter = st.selectbox("Filter by status", ["all", "open", "in_progress", "resolved"], format_func=lambda value: "All statuses" if value == "all" else value.replace("_", " ").title())
    with filter_right:
        search = st.text_input("Find ticket", placeholder="Search ticket ID or category", label_visibility="visible")
    visible = [ticket for ticket in tickets if (status_filter == "all" or ticket["status"] == status_filter) and (not search or search.casefold() in f"{ticket['ticket_id']} {ticket['category']}".casefold())]
    st.caption(f"Showing {len(visible)} of {len(tickets)} latest tickets · Message content hidden from the list")
    if not visible:
        st.info("No tickets match these filters.")
    else:
        st.dataframe(pd.DataFrame([{key: ticket[key] for key in ("ticket_id", "category", "status", "priority", "created_at", "updated_at")} for ticket in visible]), use_container_width=True, hide_index=True, column_config={"ticket_id": "Ticket", "category": "Category", "status": "Status", "priority": "Priority", "created_at": "Created", "updated_at": "Last updated"})

        st.subheader("Ticket details and action")
        ticket_map = {ticket["ticket_id"]: ticket for ticket in visible}
        ticket_id = st.selectbox("Select a ticket", list(ticket_map), format_func=lambda key: f"{key} · {ticket_map[key]['category'].replace('_', ' ').title()}")
        selected = ticket_map[ticket_id]
        detail_left, detail_right = st.columns(2)
        detail_left.write(f"**Category:** {selected['category'].replace('_', ' ').title()}")
        detail_left.write(f"**Priority:** {selected['priority'].title()}")
        detail_right.write(f"**Status:** {selected['status'].replace('_', ' ').title()}")
        detail_right.write(f"**Created:** {selected['created_at']}")
        with st.expander("View redacted customer message"):
            st.write(selected["message"] or "No message was stored.")

        with st.form("update_ticket"):
            status = st.selectbox("New status", ["open", "in_progress", "resolved"], index=["open", "in_progress", "resolved"].index(selected["status"]) if selected["status"] in {"open", "in_progress", "resolved"} else 0)
            submit = st.form_submit_button("Save ticket status", type="primary")
        if submit:
            updated, update_error = api_request("PATCH", f"/tickets/{ticket_id}", json={"status": status})
            if update_error:
                st.error(update_error)
            else:
                st.session_state["ticket_notice"] = f"{updated['ticket_id']} updated to {updated['status'].replace('_', ' ')}."
                st.rerun()
