"""任务领域模型：TaskDef、TaskProgress。"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin

TASK_KIND_DAILY = "daily"


class TaskDef(Base, IdMixin, TimestampMixin):
    """任务定义：`code` 为主键字符串；用户可见文案受合规扫描。"""

    __tablename__ = "task_defs"

    code: Mapped[str] = mapped_column(String(32), primary_key=True, autoincrement=False)
    kind: Mapped[str] = mapped_column(String(16), default=TASK_KIND_DAILY, nullable=False)
    title: Mapped[str] = mapped_column(String(64), nullable=False)
    # 计数动作，例如 feed / play
    target_action: Mapped[str] = mapped_column(String(16), nullable=False)
    target_count: Mapped[int] = mapped_column(Integer, nullable=False)
    reward_coins: Mapped[int] = mapped_column(Integer, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    __table_args__ = ({"comment": "任务定义"},)


class TaskProgress(Base, IdMixin, TimestampMixin):
    """任务进度：按北京自然日记进度，不做定时刷新。"""

    __tablename__ = "task_progress"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    pet_id: Mapped[int | None] = mapped_column(
        ForeignKey("pets.id", ondelete="SET NULL"), nullable=True
    )
    task_code: Mapped[str] = mapped_column(
        ForeignKey("task_defs.code", ondelete="CASCADE"), nullable=False
    )
    # 北京自然日
    period_date: Mapped[date] = mapped_column(Date, nullable=False)
    progress: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    claimed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    claimed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    task: Mapped[TaskDef] = relationship()

    __table_args__ = (
        UniqueConstraint(
            "task_code", "user_id", "period_date", name="uq_task_progress_task_user_period"
        ),
        {"comment": "任务进度"},
    )
