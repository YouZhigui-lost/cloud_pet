"""时间工具：服务端一律使用 UTC；"北京自然日"只在这里计算。

约定（设计文档 4.2 / 9.4）：
- 数据库中所有 datetime 以 UTC 存储；
- 接口中的时间一律 ISO 8601 UTC（例如 `2026-12-19T12:00:00Z`）；
- 涉及"自然日"的业务（任务进度、日记）使用北京时间的日期。
"""

from datetime import UTC, date, datetime, timedelta, timezone

# 北京时间 = UTC+8，无夏令时
BEIJING_TZ = timezone(timedelta(hours=8), name="Asia/Shanghai")


def utc_now() -> datetime:
    """当前 UTC 时间（带时区信息）。"""
    return datetime.now(tz=UTC)


def ensure_utc(value: datetime) -> datetime:
    """把 datetime 规范为带 UTC 时区的对象。

    SQLite 读出的时间是 naive 的（按 UTC 存储），这里补上 UTC；
    其他时区的 aware 时间则换算到 UTC。
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def to_iso_z(value: datetime) -> str:
    """输出 ISO 8601 UTC 字符串，以 Z 结尾，例如 `2026-12-19T12:00:00Z`。"""
    return ensure_utc(value).strftime("%Y-%m-%dT%H:%M:%SZ")


def beijing_now() -> datetime:
    """当前北京时间（aware）。"""
    return utc_now().astimezone(BEIJING_TZ)


def beijing_date(value: datetime | None = None) -> date:
    """给定 UTC 时间对应的北京自然日；不传则取当前时刻。"""
    base = ensure_utc(value) if value is not None else utc_now()
    return base.astimezone(BEIJING_TZ).date()


def beijing_day_start_utc(day: date) -> datetime:
    """北京自然日 `day` 的 00:00 对应的 UTC 时间，用于按日查询时间范围。"""
    start_beijing = datetime(day.year, day.month, day.day, tzinfo=BEIJING_TZ)
    return start_beijing.astimezone(UTC)
