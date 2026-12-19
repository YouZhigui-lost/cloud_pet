"""v1 路由汇总：所有业务接口挂在 `/api/v1` 下。"""

from fastapi import APIRouter

from app.api.v1 import auth, health, pets, users

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(pets.router)

__all__ = ["api_router"]
