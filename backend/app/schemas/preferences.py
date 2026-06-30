from pydantic import BaseModel
from typing import Optional, Dict, Any

class PreferencesBase(BaseModel):
    preferred_signature: Optional[str] = None
    preferred_tone: Optional[str] = "Professional"
    default_greeting: Optional[str] = None
    default_closing: Optional[str] = None
    settings_json: Optional[Dict[str, Any]] = None

class PreferencesCreate(PreferencesBase):
    pass

class PreferencesOut(PreferencesBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
