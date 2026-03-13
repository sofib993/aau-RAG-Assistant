import streamlit as st
import requests

st.set_page_config(
    page_title="AAU AI Assistant",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 AAU RAG Assistant")
st.write("Ask anything about Addis Ababa University")

# Store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_input = st.chat_input("Ask about AAU...")

if user_input:

    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    # Send to backend
    response = requests.post(
        "http://127.0.0.1:8000/ask",
        json={"query": user_input}
    )

    data = response.json()

    answer = data["answer"]
    sources = data["sources"]

    # Format sources
    source_text = ""
    if sources:
        source_text = "\n\n**Sources:**\n"
        for s in sources:
            source_text += f"- {s}\n"

    final_answer = answer + source_text

    # Show assistant response
    with st.chat_message("assistant"):
        st.markdown(final_answer)

    # Save response
    st.session_state.messages.append(
        {"role": "assistant", "content": final_answer}
    )

# --------- FOOTER ----------
st.markdown("""
<div class="footer">
© 2026 AAU AI Assistant
</div>
""", unsafe_allow_html=True)