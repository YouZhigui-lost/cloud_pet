"""通用 Pydantic 模型与类型：统一响应、分页、UTC 时间。"""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator

from app.core.response import ApiResponse, PageData
from app.core.time_utils import ensure_utc


def _ensure_utc(value: datetime) -> datetime:
    """数据库（SQLite）读出的 naive 时间按 UTC 解释，保证输出形如 `2026-12-19T12:00:00Z`。"""
    return ensure_utc(value)


UTCDatetime = Annotated[datetime, AfterValidator(_ensure_utc)]
"""UTC 时间字段：Pydantic 序列化为 ISO 8601，UTC 以 Z 结尾。"""

__all__ = ["ApiResponse", "PageData", "UTCDatetime"]
