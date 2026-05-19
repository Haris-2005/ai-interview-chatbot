import os
import json
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv

load_dotenv()

SCORER_PROMPT = """You are an expert interview evaluator. Score the candidate's answer to the interview question.

Interview Question: {question}
Candidate's Answer: {answer}
Interview Mode: {mode}

Evaluate and return a JSON object with EXACTLY these keys:
{{
  "technical_accuracy": <float 0-10>,
  "communication_quality": <float 0-10>,
  "confidence_score": <float 0-10>,
  "overall_score": <float 0-10, weighted average>,
  "feedback": "<2-3 sentences of constructive feedback>"
}}

Scoring guidelines:
- technical_accuracy: Correctness, depth, and completeness of technical content (for HR: relevance and substance)
- communication_quality: Clarity, structure, conciseness, use of examples
- confidence_score: Penalize excessive hedging ("I think maybe", "I'm not sure but"), reward assertive clear answers
- overall_score: (technical_accuracy * 0.5) + (communication_quality * 0.3) + (confidence_score * 0.2)

Return ONLY valid JSON, no markdown, no explanation."""


def score_answer(question: str, answer: str, mode: str) -> dict:
    """Score a candidate's answer using LLM-as-judge."""
    llm = ChatOpenAI(
        model="gpt-4o-mini",   # cheaper model for scoring
        temperature=0.1,
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    prompt = PromptTemplate(
        input_variables=["question", "answer", "mode"],
        template=SCORER_PROMPT,
    )

    chain = prompt | llm

    raw = chain.invoke({"question": question, "answer": answer, "mode": mode})
    content = raw.content if hasattr(raw, "content") else str(raw)

    # Strip markdown code fences if present
    content = content.strip().lstrip("```json").lstrip("```").rstrip("```").strip()

    try:
        result = json.loads(content)
    except json.JSONDecodeError:
        # Fallback safe values
        result = {
            "technical_accuracy": 5.0,
            "communication_quality": 5.0,
            "confidence_score": 5.0,
            "overall_score": 5.0,
            "feedback": "Could not parse score. Please review manually.",
        }

    # Clamp all scores to 0-10
    for key in ["technical_accuracy", "communication_quality", "confidence_score", "overall_score"]:
        result[key] = max(0.0, min(10.0, float(result.get(key, 5.0))))

    return result


def compute_session_summary(scores: list[dict]) -> dict:
    """Aggregate scores across the full interview session."""
    if not scores:
        return {}

    avg = lambda key: round(sum(s[key] for s in scores) / len(scores), 2)

    return {
        "total_questions": len(scores),
        "average_technical": avg("technical_accuracy"),
        "average_communication": avg("communication_quality"),
        "average_confidence": avg("confidence_score"),
        "average_overall": avg("overall_score"),
    }
