import json
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel
from app.api.deps import get_current_user
from app.models.user import User
from app.mcp.client import mcp_client

router = APIRouter()

class SendEmailRequest(BaseModel):
    to: str
    subject: str
    body: str

@router.get("/inbox")
async def get_inbox(current_user: User = Depends(get_current_user)):
    try:
        # Call the MCP list_emails tool
        result = await mcp_client.call_tool("list_emails", {"max_results": 10})
        # MCP tool result content is a list of TextContent objects. We extract the text.
        text_content = result[0].text
        
        # Parse the JSON string returned by the MCP server
        emails = json.loads(text_content)
        return {"emails": emails}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch emails: {str(e)}")

from app.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.email_history import EmailHistory

@router.post("/send")
async def send_email(
    request: SendEmailRequest, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    try:
        # Call the MCP send_email tool
        result = await mcp_client.call_tool("send_email", {
            "to": request.to,
            "subject": request.subject,
            "body": request.body
        })
        
        # Save to DB
        history = EmailHistory(
            user_id=current_user.id,
            subject=request.subject,
            body=request.body,
            status='sent'
        )
        db.add(history)
        await db.commit()
        
        text_content = result[0].text
        return {"status": "success", "message": text_content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")
