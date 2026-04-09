from fastapi import APIRouter

from app.api.upload import router as upload_router
from app.api.datasets import router as datasets_router
from app.api.pipeline import router as pipeline_router
from app.api.steps import router as steps_router
from app.api.sse import router as sse_router
from app.api.chat import router as chat_router

api_router = APIRouter()

api_router.include_router(upload_router, tags=["upload"])
api_router.include_router(datasets_router, tags=["datasets"])
api_router.include_router(pipeline_router, tags=["pipeline"])
api_router.include_router(steps_router, tags=["steps"])
api_router.include_router(sse_router, tags=["stream"])
api_router.include_router(chat_router, tags=["chat"])
