"""健康检查接口。"""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.config import get_settings
from app.core.deps import DB
from app.core.response import ApiResponse, ok

router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiResponse[dict], summary="健康检查（含数据库连通）")
def health(request: Request, db: DB) -> JSONResponse:
    """返回服务状态、数据库连通性与版本信息。"""
    database = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001  健康检查需要吞掉数据库异常并报告状态
        database = "error"
    settings = get_settings()
    return ok(
        {
            "status": "ok",
            "database": database,
            "version": settings.app_version,
            "env": settings.env,
        },
        request=request,
    )
