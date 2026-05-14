from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .profiles import router as profiles_router
from .onboarding import router as onboarding_router
from .matches import router as matches_router
from .messages import router as messages_router
from .feedback import router as feedback_router
from .ai import router as ai_router
from .admin import router as admin_router
from .internal import router as internal_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(profiles_router)
api_router.include_router(onboarding_router)
api_router.include_router(matches_router)
api_router.include_router(messages_router)
api_router.include_router(feedback_router)
api_router.include_router(ai_router)
api_router.include_router(admin_router)
api_router.include_router(internal_router)  # app backend bridge — secured by API key
