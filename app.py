import streamlit as st
import requests

# ===============================================================
# Page Configuration
# ===============================================================
st.set_page_config(
    page_title="Hyperthymesia Chatbot",
    page_icon="🧠",
    layout="wide",
)

# ===============================================================
# Custom CSS — Professional ChatGPT-Style UI
# ===============================================================
st.markdown("""
<style>
    body { background-color: #f7f7f8; }

    .chat-container {
        max-width: 900px;
        margin: 0 auto;
        padding-bottom: 140px;
    }

    .assistant-msg {
        background: #ffffff;
        padding: 14px 20px;
        border-radius: 14px;
        max-width: 75%;
        margin: 12px 0;
        border: 1px solid #e5e5e5;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        font-size: 16px;
    }

    .user-msg {
        background: #dbe7ff;
        padding: 14px 20px;
        border-radius: 14px;
        max-width: 75%;
        margin: 12px 0;
        margin-left: auto;
        border: 1px solid #c7d7ff;
        font-size: 16px;
    }

    .input-box {
        position: fixed;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 900px;
        max-width: 95%;
        background: white;
        padding: 16px 20px;
        border-top: 1px solid #ddd;
        box-shadow: 0 -3px 10px rgba(0,0,0,0.08);
        border-radius: 12px 12px 0 0;
    }

    .input-row {
        display: flex;
        flex-direction: row;
        align-items: center;
        gap: 12px;
    }

    .hyper-toggle span:first-child {
        font-size: 18px !important;
        margin-right: 6px;
    }

</style>
""", unsafe_allow_html=True)


# ===============================================================
# Sidebar with Image (use pixel width instead of deprecated param)
# ===============================================================
with st.sidebar:
    st.image("hyper.jpg", width=300)   # ← replaced use_column_width=True
    st.markdown("### **Hyperthymesia Chatbot**")
    st.markdown("Advanced AI Memory System")
    st.markdown("---")


# ===============================================================
# Session State
# ===============================================================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "hyper_mode" not in st.session_state:
    st.session_state.hyper_mode = False


# ===============================================================
# Main Chat Area
# ===============================================================
st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"]

    if role == "assistant":
        st.markdown(f"<div class='assistant-msg'>{content}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='user-msg'>{content}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)


# ===============================================================
# Bottom Chat Input Bar
# ===============================================================
st.markdown("<div class='input-box'>", unsafe_allow_html=True)
st.markdown("<div class='input-row'>", unsafe_allow_html=True)

# Hyper toggle inside chatbox (left)
hyper = st.checkbox("🧠 Hyper Mode", key="hyper_toggle_ui")
st.session_state.hyper_mode = hyper

# ChatGPT-style input box
user_prompt = st.chat_input("Message Hyperthymesia...")

st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)


# ===============================================================
# Backend Call
# ===============================================================
if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})

    try:
        response = requests.post(
            "http://localhost:8000/chat/message",
            json={
                "message": user_prompt,
                "hyper_mode": st.session_state.hyper_mode,
            },
            timeout=30
        )

        data = response.json()

        st.session_state.messages.append({
            "role": "assistant",
            "content": data["response"]
        })

    except Exception as e:
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Error: {str(e)}"
        })

    st.rerun()
