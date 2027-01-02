import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Customer Chat", "💬")
st.title("Talk to customer support")
st.caption("English and Roman Urdu · Never share passwords, OTPs, CNIC, or full payment details.")
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

_, top_right = st.columns([5, 1])
with top_right:
    if st.button("Clear chat", disabled=not st.session_state.chat_messages, use_container_width=True):
        st.session_state.chat_messages = []
        st.rerun()

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("status") == "clarification":
            st.info("More detail needed")
        elif message.get("status") == "escalated":
            st.warning("Sent to human support")
        if message.get("sources"):
            with st.expander("View policy sources"):
                for source in message["sources"]:
                    st.markdown(f"- **{source['source']}**, passage {source['chunk'] + 1} · relevance {source['score']:.2f}")
        if message.get("meta"):
            st.caption(message["meta"])

st.markdown("**Quick starts**")
quick_left, quick_mid, quick_right = st.columns(3)
for column, text in zip((quick_left, quick_mid, quick_right), ("Where is my order?", "What is your return policy?", "I need help with a refund.")):
    with column:
        st.button(text, key=f"quick_{text}", use_container_width=True, on_click=lambda value=text: st.session_state.update(draft_prompt=value))

language = st.radio("Reply language", ["English", "Roman Urdu"], horizontal=True, key="chat_language")
prompt = st.chat_input("How can we help? / Aapko kis cheez mein madad chahiye?")
if prompt is None:
    prompt = st.session_state.pop("draft_prompt", None)
if prompt:
    st.session_state.chat_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Checking approved support information…"):
            result, error = api_request("POST", "/chat", json={"message": prompt, "language": language})
        if error:
            st.error(error)
            st.session_state.chat_messages.append({"role": "assistant", "content": error})
        else:
            st.markdown(result["response"])
            status = "clarification" if result.get("clarification_required") else "escalated" if result.get("escalated") else None
            if status == "clarification":
                st.info("More detail needed")
            elif status == "escalated":
                st.warning("Sent to human support")
            if result.get("sources"):
                with st.expander("View policy sources"):
                    for source in result["sources"]:
                        st.markdown(f"- **{source['source']}**, passage {source['chunk'] + 1} · relevance {source['score']:.2f}")
            meta = f"Intent: {result['intent']} ({result['intent_confidence']:.0%}) · Sentiment: {result['sentiment']} · {result['response_time_ms']:.0f} ms"
            if result.get("ticket_id"):
                meta += f" · Ticket {result['ticket_id']}"
            st.caption(meta)
            st.session_state.chat_messages.append({"role": "assistant", "content": result["response"], "sources": result.get("sources", []), "meta": meta, "status": status})
