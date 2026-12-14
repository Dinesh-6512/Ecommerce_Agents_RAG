import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


def get_llm() -> ChatGroq:
    """Create a ChatGroq client using GROQ_API_KEY and GROQ_MODEL from backend/.env."""
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set in backend/.env")
    return ChatGroq(api_key=api_key, model=model, temperature=0)
