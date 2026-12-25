import streamlit as st
from app.frontend import api_request, apply_shell

apply_shell("Customer Chat", "💬")
st.title("Customer support chat")
st.caption("English and Roman Urdu supported. Avoid sharing passwords, OTPs, CNIC, or full payment details.")
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Retrieved policy sources"):
                for source in message["sources"]:
                    st.markdown(f"- **{source['source']}**, passage {source['chunk'] + 1} · relevance {source['score']}")
        if message.get("meta"):
            st.caption(message["meta"])

language = st.selectbox("Reply language", ["English", "Roman Urdu"], horizontal=True)
prompt = st.chat_input("How can we help? / Aapko kis cheez mein madad chahiye?")
if prompt:
    st.session_state.chat_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Checking approved support information…"):
            result, error = api_request("POST", "/chat", json={"message": prompt, "language": language})
        if error:
            st.error(error)
        else:
            st.markdown(result["response"])
            if result.get("sources"):
                with st.expander("Retrieved policy sources"):
                    for source in result["sources"]:
                        st.markdown(f"- **{source['source']}**, passage {source['chunk'] + 1} · relevance {source['score']}")
            meta = f"Intent: {result['intent']} ({result['intent_confidence']:.0%}) · Sentiment: {result['sentiment']} · {result['response_time_ms']:.0f} ms"
            if result.get("ticket_id"):
                meta += f" · Ticket {result['ticket_id']}"
            st.caption(meta)
            st.session_state.chat_messages.append({"role": "assistant", "content": result["response"], "sources": result.get("sources", []), "meta": meta})
