from app.graph.state import AgentState
from app.mcp.client import mcp_client
from app.agents.planner import get_llm
from pydantic import BaseModel
import json

class SearchQuery(BaseModel):
    query: str

async def reader_node(state: AgentState) -> AgentState:
    intent = state.get("user_intent", "")
    llm = get_llm().with_structured_output(SearchQuery)
    
    # Extract search query based on intent
    try:
        search_params: SearchQuery = await llm.ainvoke(f"Extract a valid Gmail search query from this intent: '{intent}'. E.g., 'is:unread', 'from:Rahul'.")
        query = search_params.query
        
        results = await mcp_client.call_tool("search_emails", {"query": query, "max_results": 3})
        # Assuming the tool returns a list of TextContent
        email_data = json.loads(results[0].text) if results else {}
    except Exception as e:
        email_data = {"error": str(e)}
        
    return {"email_data": email_data, "current_agent": "writer"}
