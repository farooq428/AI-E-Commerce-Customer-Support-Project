import pandas as pd
import streamlit as st

from app.frontend import api_request, apply_shell

apply_shell("Admin Dashboard", "📊")
st.title("Operations overview")
st.caption("A privacy-conscious snapshot of support activity and service performance.")
metrics, error = api_request("GET", "/admin/metrics")
if error:
    st.error("Could not load operations metrics.")
    st.info("Check that the API is online and that your admin token is valid in the sidebar.")
else:
    a, b, c, d = st.columns(4, gap="medium")
    a.metric("Total conversations", f"{metrics['total_queries']:,}")
    b.metric("Open tickets", f"{metrics['open_tickets']:,}")
    c.metric("Avg. response time", f"{metrics['average_response_ms']:.0f} ms")
    d.metric("Recent activity", f"{len(metrics['recent_queries'])} requests")
    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.subheader("Intent distribution")
        intents = metrics["intent_distribution"]
        if intents:
            st.bar_chart(pd.Series(intents, name="Conversations").sort_values(ascending=False), color="#28749b")
        else:
            st.info("Intent data will appear after the first customer conversation.")
    with col2:
        st.subheader("Sentiment distribution")
        sentiments = metrics["sentiment_distribution"]
        if sentiments:
            st.bar_chart(pd.Series(sentiments, name="Conversations"), color="#509578")
        else:
            st.info("Sentiment data will appear after the first customer conversation.")
    st.subheader("Recent conversations")
    st.caption("Metadata only. Customer message content is not stored in these operational logs.")
    if metrics["recent_queries"]:
        recent = pd.DataFrame(metrics["recent_queries"]).rename(columns={"response_ms": "response_time_ms", "created_at": "timestamp"})
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.info("No conversations recorded yet.")
    st.subheader("Latest support tickets")
    if metrics["recent_tickets"]:
        st.dataframe(pd.DataFrame(metrics["recent_tickets"]), use_container_width=True, hide_index=True, column_config={"ticket_id": "Ticket", "category": "Category", "status": "Status", "priority": "Priority", "created_at": "Created"})
    else:
        st.info("No tickets have been created yet.")
