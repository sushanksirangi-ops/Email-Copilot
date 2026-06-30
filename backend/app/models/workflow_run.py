from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func, JSON
from .base import Base

class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String) # running, completed, waiting_approval, failed
    state_json = Column(JSON) # To store LangGraph state
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
