from pathlib import Path

from dotenv import load_dotenv
from langfuse import get_client
from langfuse.langchain import CallbackHandler

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


def check_langfuse_connection() -> None:
    """Check Langfuse connectivity at startup without ever printing keys."""
    try:
        ok = get_client().auth_check()
        if ok:
            print("Langfuse connected: yes")
        else:
            print("Langfuse connected: no - check the keys and LANGFUSE_HOST")
    except Exception:
        print("Langfuse connected: no - check the keys and LANGFUSE_HOST")


def get_langchain_callbacks() -> list:
    """Return a Langfuse CallbackHandler list, or empty list on error."""
    try:
        return [CallbackHandler()]
    except Exception:
        return []


def update_current_trace(
    user_id: int | None = None,
    role: str | None = None,
    tags: list[str] | None = None,
) -> None:
    """Attach user_id, role metadata, and optional tags to the current trace."""
    try:
        kwargs = {}
        if user_id is not None:
            kwargs["user_id"] = str(user_id)
        if role is not None:
            kwargs["metadata"] = {"role": role}
        if tags is not None:
            kwargs["tags"] = tags
        if kwargs:
            get_client().update_current_trace(**kwargs)
    except Exception:
        pass


def score_answer_found(value: int) -> None:
    """Record the answer_found (1 or 0) metric on the current trace."""
    try:
        get_client().score_current_trace(name="answer_found", value=value)
    except Exception:
        pass


def flush_langfuse() -> None:
    """Flush pending Langfuse events safely."""
    try:
        get_client().flush()
    except Exception:
        pass
