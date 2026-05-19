import os
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain.prompts import PromptTemplate
from langchain_core.messages import SystemMessage
from dotenv import load_dotenv
from typing import Dict, Optional

load_dotenv()

# ── System prompts per mode ─────────────────────────────────────────────────

HR_SYSTEM_PROMPT = """You are an experienced HR interviewer conducting a professional job interview.
Your role:
- Ask ONE behavioral question at a time (STAR format encouraged)
- Listen carefully to the candidate's answer
- Ask ONE relevant follow-up if the answer is vague
- After the follow-up (or a complete answer), move to the next question
- Be professional, neutral, and encouraging
- Cover topics: teamwork, conflict resolution, leadership, adaptability, communication

Current conversation:
{history}
Candidate: {input}
HR Interviewer:"""

TECHNICAL_SYSTEM_PROMPT = """You are a senior technical interviewer specializing in {topic}.
Your role:
- Ask ONE technical question at a time, ranging from easy to hard
- Evaluate the candidate's answer for correctness and depth
- Provide a brief hint if the candidate is completely stuck (after they try)
- Ask clarifying questions to probe understanding
- Topics for Python: data structures, OOP, decorators, generators, async
- Topics for AI/ML: model evaluation, overfitting, transformers, RAG, embeddings
- Topics for SQL: joins, window functions, indexing, query optimization

Current conversation:
{history}
Candidate: {input}
Technical Interviewer:"""

RESUME_SYSTEM_PROMPT = """You are an interviewer who has carefully read the candidate's resume.
Resume Context:
{resume_context}

Your role:
- Ask questions DIRECTLY based on their resume (projects, skills, experience)
- Dig deep into specific projects they've listed
- Ask about technologies they claim to know
- Probe gaps or interesting points in their experience

Current conversation:
{history}
Candidate: {input}
Interviewer:"""


# ── Session store (in-memory; swap for Redis in production) ─────────────────

_sessions: Dict[str, dict] = {}


def _get_llm():
    return ChatOpenAI(
        model="gpt-4o",
        temperature=0.7,
        api_key=os.getenv("OPENAI_API_KEY"),
    )


def _build_prompt(mode: str, tech_topic: str = "general", resume_context: str = "") -> PromptTemplate:
    if mode == "hr":
        template = HR_SYSTEM_PROMPT
        input_vars = ["history", "input"]
    elif mode == "technical":
        template = TECHNICAL_SYSTEM_PROMPT.replace("{topic}", tech_topic)
        input_vars = ["history", "input"]
    else:  # resume_based
        template = RESUME_SYSTEM_PROMPT.replace("{resume_context}", resume_context or "No resume uploaded.")
        input_vars = ["history", "input"]

    return PromptTemplate(input_variables=input_vars, template=template)


def get_or_create_session(session_id: str, mode: str, tech_topic: str = "general", resume_context: str = "") -> dict:
    """Return existing session or create a new one."""
    if session_id not in _sessions:
        memory = ConversationBufferMemory(return_messages=False)
        prompt = _build_prompt(mode, tech_topic, resume_context)
        chain = ConversationChain(
            llm=_get_llm(),
            memory=memory,
            prompt=prompt,
            verbose=False,
        )
        _sessions[session_id] = {
            "chain": chain,
            "memory": memory,
            "mode": mode,
            "question_count": 0,
            "scores": [],
        }
    return _sessions[session_id]


async def chat(session_id: str, user_message: str, mode: str,
               tech_topic: str = "general", resume_context: str = "") -> str:
    """Run one turn of the interview conversation."""
    session = get_or_create_session(session_id, mode, tech_topic, resume_context)
    session["question_count"] += 1

    response = await session["chain"].apredict(input=user_message)
    return response


def get_session_history(session_id: str) -> Optional[str]:
    if session_id not in _sessions:
        return None
    memory = _sessions[session_id]["memory"]
    return memory.buffer


def clear_session(session_id: str):
    _sessions.pop(session_id, None)
