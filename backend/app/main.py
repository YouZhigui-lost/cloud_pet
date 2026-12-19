"""应用入口：`create_app()` 创建 FastAPI 实例，挂载路由、异常处理、CORS 与请求 ID 中间件。

启动：`.venv/Scripts/python -m uvicorn app.main:app --reload --port 8000`
接口文档：http://127.0.0.1:8000/docs（生产环境 ENV=production 时关闭）
"""

import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import set_request_id, setup_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """应用工厂：便于测试时传入不同配置。"""
    settings = settings or get_settings()
    setup_logging()

    app = FastAPI(
        title="萌界 Mengora API",
        version=settings.app_version,
        description="萌界（Mengora）后端接口。统一响应格式：code / message / data / request_id。",
        docs_url=None if settings.env == "production" else "/docs",
        redoc_url=None if settings.env == "production" else "/redoc",
        openapi_url=None if settings.env == "production" else "/openapi.json",
    )
    app.state.settings = settings

    # 允许的前端来源（逗号分隔）；生产环境禁止通配
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-Id"],
    )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        # 每个请求生成 UUID 作为 request_id：写入响应头、响应体与日志
        request_id = request.headers.get("X-Request-Id") or uuid.uuid4().hex
        set_request_id(request_id)
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        return response

    register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
