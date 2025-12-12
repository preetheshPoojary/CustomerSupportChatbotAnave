import streamlit as st
import requests
import json
import uuid

# Page config
st.set_page_config(
    page_title="Hobbyst Decals Support",
    page_icon="🎨",
    layout="wide"
)

# API endpoint
API_URL = "http://localhost:8000/ask"

# Initialize session state with memory IDs
if "messages" not in st.session_state:
    st.session_state.messages = []
if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# App header
st.title("🎨 Hobbyst Decals Customer Support")
st.markdown("Ask me anything about our products, policies, and services!")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("How can I help you today?"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get AI response with memory
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    API_URL,
                    json={
                        "question": prompt, 
                        "user_id": st.session_state.user_id,
                        "session_id": st.session_state.session_id,
                        "top_k": 4
                    },
                    timeout=30
                )
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "Sorry, I couldn't process your request.")
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    error_msg = "Sorry, there was an error processing your request."
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
            except Exception as e:
                error_msg = f"Connection error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Sidebar with options
with st.sidebar:
    st.header("Chat Options")
    
    # Display session info
    st.subheader("Session Info")
    st.text(f"User ID: {st.session_state.user_id[:8]}...")
    st.text(f"Session ID: {st.session_state.session_id[:8]}...")
    
    # Clear chat and start new session
    if st.button("New Chat Session"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
    
    # Clear all and new user
    if st.button("New User"):
        st.session_state.messages = []
        st.session_state.user_id = str(uuid.uuid4())
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
