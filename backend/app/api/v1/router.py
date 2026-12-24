from fastapi import APIRouter

from app.api.v1 import auth, conversations, dashboard, documents, feedback, health, playground

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(documents.admin_router)
api_router.include_router(documents.public_router)
api_router.include_router(conversations.router)
api_router.include_router(feedback.router)
api_router.include_router(playground.router)
api_router.include_router(dashboard.router)
