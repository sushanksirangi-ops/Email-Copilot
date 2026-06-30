from langgraph.graph import StateGraph, END
from app.graph.state import AgentState
from app.agents.planner import planner_node
from app.agents.reader import reader_node
from app.agents.writer import writer_node
from app.agents.reviewer import reviewer_node

def route_next_step(state: AgentState):
    agent = state.get("current_agent")
    if agent == "reader":
        return "reader"
    elif agent == "writer":
        return "writer"
    elif agent == "reviewer":
        return "reviewer"
    elif agent == "human_approval":
        return END
    elif agent == "mcp_sender":
        return END
    return END

def build_workflow():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("planner", planner_node)
    workflow.add_node("reader", reader_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)
    
    workflow.set_entry_point("planner")
    
    workflow.add_conditional_edges(
        "planner",
        route_next_step
    )
    
    workflow.add_edge("reader", "writer")
    workflow.add_edge("writer", "reviewer")
    workflow.add_conditional_edges(
        "reviewer",
        lambda state: "planner" if state.get("reviewer_feedback") != "Approved" else END
    )
    
    return workflow.compile()

app_workflow = build_workflow()
