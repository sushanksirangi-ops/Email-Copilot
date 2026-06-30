import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from pydantic import BaseModel
from app.graph.state import AgentState

class PlannerDecision(BaseModel):
    next_agent: str
    reasoning: str

import os

from dotenv import load_dotenv
load_dotenv()

def get_llm():
    # Using OpenRouter API
    return ChatOpenAI(
        model="meta-llama/llama-3.3-70b-instruct", 
        openai_api_base="https://openrouter.ai/api/v1",
        openai_api_key=os.getenv("OPENROUTER_API_KEY", "your-openrouter-key"),
        temperature=0
    )

async def planner_node(state: AgentState) -> AgentState:
    llm = get_llm().with_structured_output(PlannerDecision)
    messages = state.get("messages", [])
    
    intent = state.get("user_intent", "")
    
    if state.get("is_approved"):
        return {"current_agent": "mcp_sender", "user_intent": intent}

    sys_msg = SystemMessage(content="You are the orchestrator. Analyze the user intent. If they want to read/search emails, route to 'reader'. If they want to write/reply, route to 'writer'. Valid agents: 'reader', 'writer'.")
    try:
        decision: PlannerDecision = await llm.ainvoke([sys_msg, HumanMessage(content=intent)])
        return {"current_agent": decision.next_agent, "user_intent": intent}
    except Exception as e:
        if "429" in str(e) or "rate-limited" in str(e).lower():
            # Fallback to 'writer' if the intent contains write or draft, else 'reader'
            next_agent = "writer" if "write" in intent.lower() or "draft" in intent.lower() or "reply" in intent.lower() else "reader"
            return {"current_agent": next_agent, "user_intent": intent}
        raise e

