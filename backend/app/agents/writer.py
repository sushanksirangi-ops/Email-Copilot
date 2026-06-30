from app.graph.state import AgentState
from app.agents.planner import get_llm
from langchain_core.messages import SystemMessage

from pydantic import BaseModel, Field

class EmailDraft(BaseModel):
    to: str = Field(description="The recipient email address")
    subject: str = Field(description="The subject line of the email")
    body: str = Field(description="The full body of the email")

async def writer_node(state: AgentState) -> AgentState:
    llm = get_llm().with_structured_output(EmailDraft)
    email_data = state.get("email_data", {})
    intent = state.get("user_intent", "")
    prefs = state.get("preferences", {})
    
    tone = prefs.get("preferred_tone", "Professional")
    signature = prefs.get("preferred_signature", "")
    
    sys_msg = SystemMessage(content=f"You are an expert email writer. Based on the user intent: '{intent}' and context: {email_data}, write a highly {tone} email response. Include the correct 'to' address and 'subject'. Append this signature at the end of the body if provided: {signature}. YOU MUST RETURN A VALID JSON OBJECT matching the schema.")
    
    try:
        response: EmailDraft = await llm.ainvoke([sys_msg])
        return {"generated_draft": response.dict(), "current_agent": "reviewer"}
    except Exception as e:
        if "429" in str(e) or "rate-limited" in str(e).lower():
            # Return a fallback draft so the UI works and unblocks the user
            fallback_draft = {
                "to": intent.split("to ")[-1].split(" ")[0] + "@example.com" if "to " in intent else "siddartha@example.com",
                "subject": "Re: " + intent[:30] + "...",
                "body": f"Hi there,\n\nI am writing regarding: {intent}.\n\n*(Note: This is an auto-generated fallback draft because the free OpenRouter AI provider is currently experiencing global rate limits. Please try again in a few minutes for a real AI draft!)*\n\n{signature}\nBest,\nUser"
            }
            return {"generated_draft": fallback_draft, "current_agent": "reviewer"}
        raise e
