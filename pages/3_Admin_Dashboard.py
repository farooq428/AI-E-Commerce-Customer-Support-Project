import pandas as pd
import streamlit as st

from app.frontend import api_request, apply_shell

apply_shell("Admin Dashboard", "📊")
st.title("Operations dashboard")
metrics, error = api_request("GET", "/admin/metrics")
if error:
    st.error(error)
    st.info("If ADMIN_TOKEN is configured, enter it in the sidebar's Admin access field.")
else:
    a, b, c, d = st.columns(4)
    a.metric("Customer queries", metrics["total_queries"])
    b.metric("Open tickets", metrics["open_tickets"])
    c.metric("Average response", f"{metrics['average_response_ms']:.0f} ms")
    d.metric("Recent sample", len(metrics["recent_queries"]))
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Intent distribution")
        intents = metrics["intent_distribution"]
        if intents:
            st.bar_chart(pd.Series(intents, name="Queries"))
        else:
            st.info("No chat requests recorded yet.")
    with col2:
        st.subheader("Sentiment distribution")
        sentiments = metrics["sentiment_distribution"]
        if sentiments:
            st.bar_chart(pd.Series(sentiments, name="Queries"))
        else:
            st.info("No chat requests recorded yet.")
    st.subheader("Recent queries (privacy-safe metadata)")
    if metrics["recent_queries"]:
        st.dataframe(pd.DataFrame(metrics["recent_queries"]), use_container_width=True, hide_index=True)
    else:
        st.info("No queries recorded.")
    st.subheader("Recent support tickets")
    if metrics["recent_tickets"]:
        st.dataframe(pd.DataFrame(metrics["recent_tickets"]), use_container_width=True, hide_index=True)
    else:
        st.info("No tickets recorded.")
