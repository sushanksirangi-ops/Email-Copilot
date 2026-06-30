from fastapi import APIRouter
from . import auth, conversations, preferences, workflow, emails

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(conversations.router, prefix="/conversations", tags=["conversations"])
router.include_router(preferences.router, prefix="/preferences", tags=["preferences"])
router.include_router(workflow.router, prefix="/workflow", tags=["workflow"])
router.include_router(emails.router, prefix="/emails", tags=["emails"])
