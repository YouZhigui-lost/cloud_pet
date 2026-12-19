"""事件埋点模型：EventLog（自建埋点，只追加）。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, CompatJSON, CreatedAtMixin, IdMixin, pk_id


class EventLog(Base, IdMixin, CreatedAtMixin):
    """埋点事件：`source` 为分享链接的来源参数（PRD R45）。"""

    __tablename__ = "event_logs"

    # 未登录时的匿名设备标识，可空
    anonymous_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_id: Mapped[int | None] = mapped_column(
        pk_id(), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    event: Mapped[str] = mapped_column(String(64), nullable=False)
    # 事件属性
    props: Mapped[dict] = mapped_column(CompatJSON, default=dict, nullable=False)
    # 客户端上报时间（UTC）
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    # 分享来源参数，可空
    source: Mapped[str | None] = mapped_column(String(64), nullable=True)

    __table_args__ = (
        Index("ix_event_logs_event_ts", "event", "ts"),
        Index("ix_event_logs_user_id_ts", "user_id", "ts"),
        {"comment": "埋点事件（只追加）"},
    )
