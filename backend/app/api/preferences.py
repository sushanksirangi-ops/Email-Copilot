from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.preferences import Preferences
from app.schemas.preferences import PreferencesCreate, PreferencesOut

router = APIRouter()

@router.get("/", response_model=PreferencesOut)
async def get_preferences(
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Preferences).where(Preferences.user_id == current_user.id))
    pref = result.scalars().first()
    if not pref:
        pref = Preferences(user_id=current_user.id)
        db.add(pref)
        await db.commit()
        await db.refresh(pref)
    return pref

@router.put("/", response_model=PreferencesOut)
async def update_preferences(
    prefs: PreferencesCreate, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Preferences).where(Preferences.user_id == current_user.id))
    pref = result.scalars().first()
    if not pref:
        pref = Preferences(user_id=current_user.id, **prefs.model_dump(exclude_unset=True))
        db.add(pref)
    else:
        for key, value in prefs.model_dump(exclude_unset=True).items():
            setattr(pref, key, value)
    
    await db.commit()
    await db.refresh(pref)
    return pref
