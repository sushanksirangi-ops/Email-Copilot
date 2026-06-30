from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversation import Conversation
from app.schemas.conversation import ConversationCreate, ConversationOut

router = APIRouter()

@router.get("/", response_model=List[ConversationOut])
async def list_conversations(
    skip: int = 0, limit: int = 100, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Conversation).where(Conversation.user_id == current_user.id).offset(skip).limit(limit))
    return result.scalars().all()

@router.post("/", response_model=ConversationOut)
async def create_conversation(
    conv: ConversationCreate, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    new_conv = Conversation(title=conv.title, user_id=current_user.id)
    db.add(new_conv)
    await db.commit()
    await db.refresh(new_conv)
    return new_conv

from app.models.email_history import EmailHistory
from sqlalchemy import func

@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Total drafts generated
    drafts_result = await db.execute(select(func.count(EmailHistory.id)).where(EmailHistory.user_id == current_user.id))
    drafts_count = drafts_result.scalar() or 0
    
    # Total sent
    sent_result = await db.execute(select(func.count(EmailHistory.id)).where(EmailHistory.user_id == current_user.id, EmailHistory.status == 'sent'))
    sent_count = sent_result.scalar() or 0
    
    return {
        "emailsGenerated": drafts_count,
        "repliesSent": sent_count,
        "draftsCreated": drafts_count - sent_count
    }
