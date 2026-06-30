from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class ConversationBase(BaseModel):
    title: str

class ConversationCreate(ConversationBase):
    pass

class ConversationOut(ConversationBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class EmailHistoryBase(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    status: str
    metadata_json: Optional[Dict[str, Any]] = None

class EmailHistoryOut(EmailHistoryBase):
    id: int
    user_id: int
    conversation_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
