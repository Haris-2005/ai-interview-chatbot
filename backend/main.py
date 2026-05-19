from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI(title="AI Interview Prep Chatbot")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

conversation_history = {}

class ChatRequest(BaseModel):
    session_id: str
    user_message: str
    mode: str = "hr"

class ChatResponse(BaseModel):
    session_id: str
    bot_message: str

@app.get("/")
def root():
    return {"message": "AI Interview Prep Chatbot API is running 🚀"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if req.session_id not in conversation_history:
        if req.mode == "hr":
            system = "You are an experienced HR interviewer. Ask one behavioral interview question at a time. Evaluate answers and give feedback. Be professional and encouraging."
        elif req.mode == "technical":
            system = "You are a senior technical interviewer. Ask Python, AI/ML, and SQL questions one at a time. Evaluate answers for correctness and depth."
        else:
            system = "You are a helpful interview coach. Ask resume-based interview questions and give constructive feedback."
        conversation_history[req.session_id] = [{"role": "system", "content": system}]

    conversation_history[req.session_id].append({"role": "user", "content": req.user_message})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=conversation_history[req.session_id],
        temperature=0.7,
    )

    bot_message = response.choices[0].message.content
    conversation_history[req.session_id].append({"role": "assistant", "content": bot_message})

    return ChatResponse(session_id=req.session_id, bot_message=bot_message)

@app.delete("/session/{session_id}")
def clear_session(session_id: str):
    conversation_history.pop(session_id, None)
    return {"message": "Session cleared"}
