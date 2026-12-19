"""储蓄罐领域模型：SavingGoal、SavingRecord。

说明：储蓄罐只是用户自己记录的数字，没有任何资金与支付字段（PRD 5.4、第 6 章）。
"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, CreatedAtMixin, IdMixin, TimestampMixin

SAVING_STATUS_ACTIVE = "active"
SAVING_STATUS_ACHIEVED = "achieved"
SAVING_STATUS_ABANDONED = "abandoned"


class SavingGoal(Base, IdMixin, TimestampMixin):
    """储蓄目标：同时只能有 1 个进行中的目标（部分唯一索引保证）。"""

    __tablename__ = "saving_goals"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(32), nullable=False)
    # 目标金额，整数"分"
    target_amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    # active / achieved / abandoned
    status: Mapped[str] = mapped_column(String(16), default=SAVING_STATUS_ACTIVE, nullable=False)
    # 储蓄罐达成后赠送的接种是否已发放（PRD 5.1.3）
    free_vaccination_granted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # V3 与持牌机构合作时预留
    linked_account_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    achieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    records: Mapped[list[SavingRecord]] = relationship(back_populates="goal")

    __table_args__ = (
        # 一个用户同时只能有一个"进行中"的目标；两种方言都支持部分索引
        Index(
            "uq_saving_goals_active_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
            sqlite_where=text("status = 'active'"),
        ),
        Index("ix_saving_goals_user_id_status", "user_id", "status"),
        {"comment": "储蓄目标"},
    )


class SavingRecord(Base, IdMixin, CreatedAtMixin):
    """记一笔"已存"：只追加。"""

    __tablename__ = "saving_records"

    goal_id: Mapped[int] = mapped_column(
        ForeignKey("saving_goals.id", ondelete="CASCADE"), nullable=False
    )
    # 本次记录金额，整数"分"
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    goal: Mapped[SavingGoal] = relationship(back_populates="records")

    __table_args__ = (
        Index("ix_saving_records_goal_id_created_at", "goal_id", "created_at"),
        {"comment": "储蓄记录（只追加）"},
    )
