from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func, JSON
from .base import Base

class EmailHistory(Base):
    __tablename__ = "email_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    subject = Column(String)
    body = Column(String)
    status = Column(String) # generated, approved, rejected, sent
    metadata_json = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
