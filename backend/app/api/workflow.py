import asyncio
import json
from fastapi import APIRouter, Depends, Request
from sse_starlette.sse import EventSourceResponse
from typing import Dict, Any
from pydantic import BaseModel

from app.api.deps import get_current_user
from app.models.user import User
from app.graph.workflow import app_workflow

router = APIRouter()

class WorkflowRequest(BaseModel):
    intent: str

@router.post("/run")
async def run_workflow(
    request: Request,
    workflow_req: WorkflowRequest, 
    current_user: User = Depends(get_current_user)
):
    async def event_generator():
        initial_state = {
            "messages": [{"role": "user", "content": workflow_req.intent}],
            "user_intent": workflow_req.intent,
            "is_approved": False,
            "requires_human_approval": False
        }
        
        try:
            async for event in app_workflow.astream(initial_state, stream_mode="updates"):
                if await request.is_disconnected():
                    break
                
                for node, updates in event.items():
                    yield {
                        "event": "update",
                        "data": json.dumps({"node": node, "status": "completed"})
                    }
                    
                    if node == "human_approval" or updates.get("requires_human_approval"):
                        draft = updates.get("generated_draft")
                        
                        # Save draft to DB
                        if draft:
                            try:
                                from sqlalchemy.future import select
                                from app.models.email_history import EmailHistory
                                from app.core.database import SessionLocal
                                async with SessionLocal() as db_session:
                                    history = EmailHistory(
                                        user_id=current_user.id,
                                        subject=draft.get("subject", "Draft"),
                                        body=draft.get("body", ""),
                                        status='generated'
                                    )
                                    db_session.add(history)
                                    await db_session.commit()
                            except Exception as db_e:
                                print("DB Error:", db_e)

                        yield {
                            "event": "waiting_approval",
                            "data": json.dumps({"draft": draft})
                        }
                        
            yield {
                "event": "done",
                "data": "{}"
            }
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"detail": str(e)})
            }

    return EventSourceResponse(event_generator())
