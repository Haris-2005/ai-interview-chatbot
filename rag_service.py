import os
import uuid
from typing import List, Tuple
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from dotenv import load_dotenv

load_dotenv()

CHROMA_PERSIST_DIR = "./data/chroma_db"

# In-memory stores per session (swap for persistent Chroma in production)
_vector_stores: dict = {}


def _get_embeddings():
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=os.getenv("OPENAI_API_KEY"),
    )


def ingest_resume_text(session_id: str, text: str) -> Chroma:
    """Split resume text and store in ChromaDB for this session."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )
    chunks = splitter.create_documents([text])

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=_get_embeddings(),
        collection_name=f"resume_{session_id}",
        persist_directory=os.path.join(CHROMA_PERSIST_DIR, session_id),
    )
    _vector_stores[session_id] = vectorstore
    return vectorstore


def ingest_resume_pdf(session_id: str, pdf_path: str) -> Chroma:
    """Load PDF, extract text, and ingest into ChromaDB."""
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(pages)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=_get_embeddings(),
        collection_name=f"resume_{session_id}",
        persist_directory=os.path.join(CHROMA_PERSIST_DIR, session_id),
    )
    _vector_stores[session_id] = vectorstore
    return vectorstore


def retrieve_resume_context(session_id: str, query: str, k: int = 4) -> str:
    """Retrieve top-k relevant resume chunks for a query."""
    if session_id not in _vector_stores:
        return ""

    vectorstore = _vector_stores[session_id]
    docs = vectorstore.similarity_search(query, k=k)
    return "\n\n".join(doc.page_content for doc in docs)


def extract_skills_from_text(text: str) -> List[str]:
    """Simple keyword extraction for skills section (extend with NLP as needed)."""
    skill_keywords = [
        "Python", "SQL", "Machine Learning", "Deep Learning", "NLP",
        "TensorFlow", "PyTorch", "FastAPI", "Django", "Flask",
        "LangChain", "OpenAI", "AWS", "GCP", "Azure", "Docker",
        "Kubernetes", "Git", "React", "JavaScript", "TypeScript",
        "Pandas", "NumPy", "Scikit-learn", "Transformers", "FAISS",
        "ChromaDB", "RAG", "Streamlit", "PostgreSQL", "MongoDB",
    ]
    found = [skill for skill in skill_keywords if skill.lower() in text.lower()]
    return found


def cleanup_session(session_id: str):
    """Remove session vector store from memory."""
    _vector_stores.pop(session_id, None)
