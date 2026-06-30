from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph.message import add_messages
from typing_extensions import Annotated
import operator

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    user_intent: Optional[str]
    email_data: Optional[Dict[str, Any]]
    generated_draft: Optional[Dict[str, Any]]
    reviewer_feedback: Optional[str]
    is_approved: bool
    requires_human_approval: bool
    current_agent: str
    preferences: Optional[Dict[str, Any]]
