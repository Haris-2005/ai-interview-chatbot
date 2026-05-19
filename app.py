import streamlit as st
import ollama

st.set_page_config(page_title="AI Interview Prep", page_icon="🤖", layout="wide")

# ── Beautiful Custom CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Background */
    .stApp { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); }
    
    /* Title */
    h1 { 
        text-align: center;
        background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem !important;
        font-weight: 800 !important;
        padding: 20px 0;
    }
    
    /* Caption */
    .stCaption { text-align: center; color: #8892b0 !important; }

    /* Chat messages */
    .stChatMessage {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 16px !important;
        padding: 16px !important;
        margin: 8px 0 !important;
        backdrop-filter: blur(10px);
    }

    /* Input box */
    .stChatInputContainer {
        background: rgba(255,255,255,0.05) !important;
        border: 2px solid #a78bfa !important;
        border-radius: 16px !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(255,255,255,0.03) !important;
        border-right: 1px solid rgba(255,255,255,0.1) !important;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #a78bfa, #60a5fa) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 10px !important;
        transition: all 0.3s !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(167,139,250,0.4) !important;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(167,139,250,0.3) !important;
        border-radius: 10px !important;
        color: white !important;
    }

    /* Info box */
    .stInfo {
        background: rgba(96,165,250,0.1) !important;
        border: 1px solid rgba(96,165,250,0.3) !important;
        border-radius: 10px !important;
    }

    /* Stats cards */
    .stat-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
        margin: 4px 0;
    }
    .stat-number {
        font-size: 28px;
        font-weight: bold;
        background: linear-gradient(90deg, #a78bfa, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .stat-label {
        font-size: 12px;
        color: #8892b0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Mode badge */
    .mode-badge {
        display: inline-block;
        background: linear-gradient(90deg, #a78bfa33, #60a5fa33);
        border: 1px solid #a78bfa66;
        border-radius: 20px;
        padding: 4px 14px;
        font-size: 13px;
        color: #a78bfa;
        margin: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "question_count" not in st.session_state:
    st.session_state.question_count = 0

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("<h1>🤖 AI Interview Coach</h1>", unsafe_allow_html=True)
st.caption("✨ Powered by Llama 3.2 • 100% Free • No API Key • Works Offline")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    st.markdown("---")

    mode = st.selectbox("🎯 Interview Mode", [
        "HR Round 🧑‍💼",
        "Technical - Python 🐍",
        "Technical - AI/ML 🧠",
        "Technical - SQL 🗄️",
    ])

    difficulty = st.selectbox("📊 Difficulty Level", ["Easy", "Medium", "Hard"])

    st.markdown("---")

    # Stats
    st.markdown("### 📈 Session Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{st.session_state.question_count}</div>
            <div class="stat-label">Questions</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(st.session_state.messages)}</div>
            <div class="stat-label">Messages</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    if st.button("🔄 New Interview", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_history = []
        st.session_state.question_count = 0
        st.rerun()

    st.markdown("---")

    # Current mode badge
    st.markdown("### 🏷️ Current Mode")
    st.markdown(f'<span class="mode-badge">{mode}</span>', unsafe_allow_html=True)
    st.markdown(f'<span class="mode-badge">📊 {difficulty}</span>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.info("Use the **STAR method**: Situation → Task → Action → Result")

# ── Welcome Message ───────────────────────────────────────────────────────────
if not st.session_state.messages:
    welcome = """👋 **Welcome to AI Interview Coach!**

I'm powered by **Llama 3.2** running locally on your machine.

**What I can do:**
- 🧑‍💼 Mock HR behavioral interviews
- 🐍 Python technical questions  
- 🧠 AI/ML concept questions
- 🗄️ SQL query challenges

Type **'start'** to begin your interview! Good luck! 🚀"""
    st.session_state.messages.append({"role": "assistant", "content": welcome})

# ── Chat Display ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Chat Input ────────────────────────────────────────────────────────────────
if prompt := st.chat_input("💬 Type your answer here..."):
    st.session_state.question_count += 1
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # System prompts
    prompts = {
        "HR Round 🧑‍💼": f"You are an experienced HR interviewer doing a {difficulty} level interview. Ask ONE behavioral question at a time. After each answer give brief feedback then ask next question. Be professional and encouraging.",
        "Technical - Python 🐍": f"You are a senior Python developer doing a {difficulty} level interview. Ask ONE Python question at a time about data structures, OOP, decorators, generators. After each answer explain if correct then ask next.",
        "Technical - AI/ML 🧠": f"You are an AI/ML expert doing a {difficulty} level interview. Ask ONE question at a time about ML, deep learning, NLP, transformers. After each answer give feedback then ask next.",
        "Technical - SQL 🗄️": f"You are a database expert doing a {difficulty} level SQL interview. Ask ONE question at a time about joins, window functions, indexing. After each answer explain if correct then ask next.",
    }

    st.session_state.chat_history.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            response = ollama.chat(
                model="llama3.2",
                messages=[{"role": "system", "content": prompts[mode]}] + st.session_state.chat_history
            )
            bot_message = response["message"]["content"]
        st.markdown(bot_message)

    st.session_state.chat_history.append({"role": "assistant", "content": bot_message})
    st.session_state.messages.append({"role": "assistant", "content": bot_message})
    st.rerun()