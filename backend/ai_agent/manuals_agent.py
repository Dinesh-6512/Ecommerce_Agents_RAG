from ai_agent.state import AgentState
from rag.agentic_rag import run_manual_rag


def run_manuals_agent(state: AgentState) -> AgentState:
    """Run the Agentic RAG flow for product manual questions and return answer with sources."""
    result = run_manual_rag(state["question"])
    sources = [
        {
            "manual_name": s.get("manual_name", ""),
            "section": s.get("section", ""),
            "download_url": s.get("download_url", ""),
        }
        for s in result.get("sources", [])
    ]
    return {
        "answer": result.get("answer", "not found in the manuals"),
        "sources": sources,
    }
