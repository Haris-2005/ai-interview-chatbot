import streamlit as st
import requests
import uuid

API_BASE = "http://localhost:8000"

st.set_page_config(page_title="AI Interview Prep", page_icon="🤖", layout="wide")
st.title("🤖 AI Interview Prep Chatbot")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown("## ⚙️ Settings")
    mode = st.selectbox("Interview Mode", ["hr", "technical", "resume_based"], 
                        format_func=lambda x: {"hr":"🧑‍💼 HR Round","technical":"💻 Technical","resume_based":"📄 Resume Based"}[x])
    st.markdown("---")
    if st.button("🔄 New Session", use_container_width=True):
        requests.delete(f"{API_BASE}/session/{st.session_state.session_id}")
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    st.markdown(f"**Session ID:** `{st.session_state.session_id[:8]}...`")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown("👋 Hello! I'm your AI Interview Coach. Type **'start'** to begin your interview!")

if prompt := st.chat_input("Type your answer here..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("Thinking..."):
        try:
            resp = requests.post(f"{API_BASE}/chat", json={
                "session_id": st.session_state.session_id,
                "user_message": prompt,
                "mode": mode,
            }, timeout=30)
            bot_msg = resp.json()["bot_message"]
        except Exception as e:
            bot_msg = f"❌ Error: {str(e)}"

    st.session_state.messages.append({"role": "assistant", "content": bot_msg})
    with st.chat_message("assistant"):
        st.markdown(bot_msg)
