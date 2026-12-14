from typing import Any, Dict, List, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    user_id: int
    role: str
    request_id: str
    route: str
    answer: str
    sources: List[Dict[str, Any]]
