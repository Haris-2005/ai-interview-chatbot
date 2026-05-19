from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uuid, os, shutil

from backend.models.schemas import (
    ChatRequest, ChatResponse, ResumeUploadResponse,
    SessionSummary, ScoreBreakdown,
)
from backend.services import interview_chain, scorer, rag_service

app = FastAPI(
    title="AI Interview Prep Chatbot",
    description="Portfolio project: Resume-based mock interview with scoring",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "./data/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ── In-memory score store ───────────────────────────────────────────────────
_session_scores: dict[str, list] = {}
_session_questions: dict[str, list] = {}  # tracks last bot question per session


# ── Endpoints ───────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"message": "AI Interview Prep Chatbot API is running 🚀"}


@app.post("/session/new")
def new_session():
    """Generate a new session ID."""
    return {"session_id": str(uuid.uuid4())}


@app.post("/resume/upload", response_model=ResumeUploadResponse)
async def upload_resume(session_id: str, file: UploadFile = File(...)):
    """Upload a resume PDF and index it into ChromaDB."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    save_path = os.path.join(UPLOAD_DIR, f"{session_id}_{file.filename}")
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Ingest into ChromaDB
    vectorstore = rag_service.ingest_resume_pdf(session_id, save_path)

    # Extract raw text for skill detection
    from langchain_community.document_loaders import PyPDFLoader
    loader = PyPDFLoader(save_path)
    pages = loader.load()
    full_text = " ".join(p.page_content for p in pages)

    skills = rag_service.extract_skills_from_text(full_text)
    topics = list({s for s in skills if s in ["Python", "SQL", "Machine Learning", "AI/ML", "Deep Learning"]})

    return ResumeUploadResponse(
        session_id=session_id,
        message="Resume uploaded and indexed successfully.",
        extracted_skills=skills,
        suggested_topics=topics or ["General"],
    )


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    """Main chat endpoint: send a message, get interviewer response + score."""
    session_id = req.session_id
    mode = req.mode.value
    tech_topic = req.tech_topic.value if req.tech_topic else "general"

    # Get resume context if mode is resume_based
    resume_context = ""
    if mode == "resume_based":
        resume_context = rag_service.retrieve_resume_context(
            session_id, query=req.user_message
        )

    # Score the user's answer against the last question (if any)
    score_data = None
    last_question = _session_questions.get(session_id, [""])[0] if session_id in _session_questions else ""
    if last_question and req.user_message.strip():
        raw_score = scorer.score_answer(
            question=last_question,
            answer=req.user_message,
            mode=mode,
        )
        score_data = ScoreBreakdown(**raw_score)
        _session_scores.setdefault(session_id, []).append(raw_score)

    # Get next question / response from LangChain
    bot_message = await interview_chain.chat(
        session_id=session_id,
        user_message=req.user_message,
        mode=mode,
        tech_topic=tech_topic,
        resume_context=resume_context,
    )

    # Store bot's message as "last question" for next scoring round
    _session_questions[session_id] = [bot_message]

    question_number = len(_session_scores.get(session_id, []))

    return ChatResponse(
        session_id=session_id,
        bot_message=bot_message,
        score=score_data,
        question_number=question_number,
        is_complete=False,
    )


@app.get("/session/{session_id}/summary", response_model=SessionSummary)
def session_summary(session_id: str):
    """Return aggregate scores and feedback for the completed session."""
    scores = _session_scores.get(session_id, [])
    if not scores:
        raise HTTPException(status_code=404, detail="No scores found for this session.")

    summary = scorer.compute_session_summary(scores)
    strengths, improvements = _analyze_strengths(scores)

    return SessionSummary(
        session_id=session_id,
        total_questions=summary["total_questions"],
        average_score=summary["average_overall"],
        strengths=strengths,
        areas_to_improve=improvements,
        detailed_scores=[ScoreBreakdown(**s) for s in scores],
    )


@app.delete("/session/{session_id}")
def end_session(session_id: str):
    """Clean up session data."""
    interview_chain.clear_session(session_id)
    rag_service.cleanup_session(session_id)
    _session_scores.pop(session_id, None)
    _session_questions.pop(session_id, None)
    return {"message": "Session ended."}


def _analyze_strengths(scores: list[dict]) -> tuple[list[str], list[str]]:
    avg = lambda key: sum(s[key] for s in scores) / len(scores)
    strengths, improvements = [], []

    if avg("technical_accuracy") >= 7:
        strengths.append("Strong technical knowledge")
    else:
        improvements.append("Deepen technical understanding")

    if avg("communication_quality") >= 7:
        strengths.append("Clear and structured communication")
    else:
        improvements.append("Work on answer structure (use STAR or bullet points)")

    if avg("confidence_score") >= 7:
        strengths.append("Confident delivery")
    else:
        improvements.append("Reduce hedging language; speak with more conviction")

    return strengths, improvements
