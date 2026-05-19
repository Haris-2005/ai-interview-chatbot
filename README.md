# 🤖 AI Interview Prep Chatbot
> Portfolio Project | FastAPI + LangChain + Streamlit + ChromaDB

---

## 📁 Project Structure

```
ai_interview_chatbot/
├── README.md
├── requirements.txt
├── .env.example
│
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── routers/
│   │   ├── chat.py          # Chat endpoints
│   │   └── resume.py        # Resume upload & parsing
│   ├── services/
│   │   ├── interview_chain.py   # LangChain interview logic
│   │   ├── resume_parser.py     # PDF/text resume parsing
│   │   ├── rag_service.py       # ChromaDB RAG pipeline
│   │   └── scorer.py            # Answer scoring logic
│   └── models/
│       └── schemas.py       # Pydantic models
│
├── frontend/
│   └── app.py               # Streamlit UI
│
└── data/
    └── resumes/             # Uploaded resumes (gitignored)
```

---

## 🚀 Features

| Feature | Tech Used |
|---|---|
| HR & Technical mock interviews | LangChain + OpenAI |
| Resume-based question generation | ChromaDB + RAG |
| Answer scoring (technical + communication) | LangChain LLM-as-judge |
| Python / AI / SQL question sets | Prompt engineering |
| Conversation memory | LangChain ConversationBufferMemory |
| REST API | FastAPI |
| Portfolio-ready UI | Streamlit |

---

## ⚙️ Setup

### 1. Clone & Install
```bash
git clone <your-repo>
cd ai_interview_chatbot
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Add your OPENAI_API_KEY (or GEMINI_API_KEY)
```

### 3. Run Backend
```bash
uvicorn backend.main:app --reload --port 8000
```

### 4. Run Frontend
```bash
streamlit run frontend/app.py
```

---

## 🧠 Architecture

```
User (Streamlit UI)
     ↓ HTTP
FastAPI Backend
     ↓
LangChain Chain
  ├── ConversationMemory   (tracks full interview session)
  ├── RAG Retriever        (ChromaDB resume context)
  └── LLM (OpenAI GPT-4)
       ↓
  Response + Score
```

---

## 📊 Scoring System

Each answer is evaluated on:
- **Technical Accuracy** (0-10): Correctness of the answer
- **Communication Quality** (0-10): Clarity, structure, brevity
- **Confidence Score** (0-10): Based on hedging language detection
- **Overall Score** (weighted average)

---

## 💡 Interview Modes

1. **HR Round** – Behavioral questions (STAR format evaluation)
2. **Technical Round** – Python, AI/ML, SQL questions
3. **Resume-Based** – Questions generated from your uploaded resume
