"""记录领域模型：Badge、UserBadge、DiaryEntry。"""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin


class Badge(Base, TimestampMixin):
    """徽章定义：`code` 为主键字符串（疫苗徽章 + 固定成就）。"""

    __tablename__ = "badges"

    code: Mapped[str] = mapped_column(String(32), primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    icon_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    __table_args__ = ({"comment": "徽章定义"},)


class UserBadge(Base, IdMixin, TimestampMixin):
    """用户获得的徽章。"""

    __tablename__ = "user_badges"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    pet_id: Mapped[int | None] = mapped_column(
        ForeignKey("pets.id", ondelete="SET NULL"), nullable=True
    )
    badge_code: Mapped[str] = mapped_column(
        ForeignKey("badges.code", ondelete="CASCADE"), nullable=False
    )
    earned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    badge: Mapped[Badge] = relationship()

    __table_args__ = (
        UniqueConstraint("user_id", "badge_code", "pet_id", name="uq_user_badges_user_badge_pet"),
        {"comment": "用户徽章"},
    )


class DiaryEntry(Base, IdMixin, TimestampMixin):
    """宠物日记：按北京自然日一条。"""

    __tablename__ = "diary_entries"

    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # 北京自然日
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    # 生成所用的模板 id
    template_id: Mapped[str] = mapped_column(String(32), nullable=False)

    __table_args__ = (
        UniqueConstraint("pet_id", "entry_date", name="uq_diary_entries_pet_date"),
        {"comment": "宠物日记"},
    )
