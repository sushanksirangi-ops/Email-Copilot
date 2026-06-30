from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from .base import Base

class Preferences(Base):
    __tablename__ = "preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    preferred_signature = Column(String)
    preferred_tone = Column(String, default="Professional")
    default_greeting = Column(String)
    default_closing = Column(String)
    settings_json = Column(JSON)
