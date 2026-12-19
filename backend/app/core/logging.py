"""日志与请求 ID。

每个请求进入时生成一个 UUID 作为 `request_id`，写入：
- 响应头 `X-Request-Id` 与响应体 `request_id`；
- 该请求内所有日志记录（通过 ContextVar + logging.Filter 注入），便于按请求排查。
"""

import logging
import sys
from contextvars import ContextVar
from typing import Any

_request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] [request_id=%(request_id)s] %(message)s"


class RequestIdFilter(logging.Filter):
    """把当前上下文中的 request_id 注入每条日志记录。"""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = _request_id_var.get()  # type: ignore[attr-defined]
        return True


def setup_logging(level: int = logging.INFO) -> None:
    """初始化根日志器：统一格式、输出到标准错误、带 request_id。重复调用不会叠加处理器。"""
    root = logging.getLogger()
    if any(isinstance(h, logging.StreamHandler) for h in root.handlers):
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    handler.addFilter(RequestIdFilter())
    root.addHandler(handler)
    root.setLevel(level)


def set_request_id(request_id: str) -> None:
    """在当前请求上下文中设置 request_id。"""
    _request_id_var.set(request_id)


def get_request_id() -> str:
    """读取当前请求上下文中的 request_id，不在请求上下文中时返回 "-"。"""
    return _request_id_var.get()


def get_logger(name: str) -> "Logger":
    """获取带类型提示的日志器。"""
    return Logger(logging.getLogger(name))


class Logger:
    """日志器的轻量封装，统一携带 request_id，便于后续替换为结构化日志。"""

    def __init__(self, logger: logging.Logger) -> None:
        self._logger = logger

    def _log(self, level: int, msg: str, args: tuple[Any, ...], extra: dict[str, Any]) -> None:
        """统一转发：支持 `%s` 格式化参数与结构化附加字段。"""
        self._logger.log(level, msg, *args, extra={"extra": extra} if extra else None)

    def debug(self, msg: str, *args: Any, **extra: Any) -> None:
        self._log(logging.DEBUG, msg, args, extra)

    def info(self, msg: str, *args: Any, **extra: Any) -> None:
        self._log(logging.INFO, msg, args, extra)

    def warning(self, msg: str, *args: Any, **extra: Any) -> None:
        self._log(logging.WARNING, msg, args, extra)

    def error(self, msg: str, *args: Any, **extra: Any) -> None:
        self._log(logging.ERROR, msg, args, extra)

    def exception(self, msg: str, *args: Any, **extra: Any) -> None:
        """记录异常堆栈；同样支持 `%s` 格式化参数。"""
        self._logger.exception(msg, *args, extra={"extra": extra} if extra else None)
