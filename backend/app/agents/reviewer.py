from app.graph.state import AgentState
from app.agents.planner import get_llm
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel

class ReviewDecision(BaseModel):
    is_approved: bool
    feedback: str

async def reviewer_node(state: AgentState) -> AgentState:
    llm = get_llm().with_structured_output(ReviewDecision)
    draft = state.get("generated_draft", "")
    intent = state.get("user_intent", "")
    
    sys_msg = SystemMessage(content="You are an expert email reviewer. Review the draft against the intent. Is it professional and accurate?")
    user_msg = HumanMessage(content=f"Intent: {intent}\nDraft: {draft}")
    
    decision: ReviewDecision = await llm.ainvoke([sys_msg, user_msg])
    
    if decision.is_approved:
        return {"reviewer_feedback": "Approved", "requires_human_approval": True, "current_agent": "human_approval", "generated_draft": draft}
    else:
        return {"reviewer_feedback": decision.feedback, "current_agent": "planner", "generated_draft": draft}
