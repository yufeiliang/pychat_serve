from fastapi import APIRouter

from app.api.v1.user_api import router as user_router
from app.api.v1.upload_api import router as upload_router
from app.api.v1.chat_api import router as chat_router
from app.api.v1.redis_api import router as redis_router
from app.api.v1.auth_api import router as auth_router
from app.config import settings

# 总路由
api_router = APIRouter(prefix=settings.PREFIX_HEAD)

# 注册子路由
api_router.include_router(user_router)

api_router.include_router(upload_router)

api_router.include_router(chat_router)
api_router.include_router(redis_router)
api_router.include_router(auth_router)
