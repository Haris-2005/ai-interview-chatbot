from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class InterviewMode(str, Enum):
    HR = "hr"
    TECHNICAL = "technical"
    RESUME_BASED = "resume_based"


class TechTopic(str, Enum):
    PYTHON = "python"
    AI_ML = "ai_ml"
    SQL = "sql"
    GENERAL = "general"


class ChatRequest(BaseModel):
    session_id: str
    user_message: str
    mode: InterviewMode = InterviewMode.HR
    tech_topic: Optional[TechTopic] = None


class ScoreBreakdown(BaseModel):
    technical_accuracy: float   # 0-10
    communication_quality: float  # 0-10
    confidence_score: float     # 0-10
    overall_score: float        # weighted average
    feedback: str


class ChatResponse(BaseModel):
    session_id: str
    bot_message: str
    score: Optional[ScoreBreakdown] = None
    question_number: int
    is_complete: bool = False


class ResumeUploadResponse(BaseModel):
    session_id: str
    message: str
    extracted_skills: List[str]
    suggested_topics: List[str]


class SessionSummary(BaseModel):
    session_id: str
    total_questions: int
    average_score: float
    strengths: List[str]
    areas_to_improve: List[str]
    detailed_scores: List[ScoreBreakdown]
