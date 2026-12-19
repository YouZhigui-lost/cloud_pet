"""宠物相关的请求 / 响应模型。"""

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.common import UTCDatetime

NAME_MIN_LENGTH = 1
NAME_MAX_LENGTH = 20


class Species(StrEnum):
    """宠物种类：猫、狗（PRD Q6）。"""

    CAT = "cat"
    DOG = "dog"


class Gender(StrEnum):
    """宠物性别。"""

    MALE = "male"
    FEMALE = "female"


class AppearanceKind(StrEnum):
    """形象来源：手动捏宠；ai 为 V3 预留。"""

    MANUAL = "manual"
    AI = "ai"


class PetCreateRequest(BaseModel):
    """创建宠物。框架阶段 `appearance` 只校验为"字符串键值对象"，部件合法性留给捏宠模块。"""

    name: str = Field(min_length=NAME_MIN_LENGTH, max_length=NAME_MAX_LENGTH)
    species: Species
    gender: Gender = Gender.FEMALE
    birthday: date | None = None
    appearance: dict[str, str] = Field(default_factory=dict)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, value: str) -> str:
        """去掉首尾空白，并禁止纯空白名称。"""
        stripped = value.strip()
        if not stripped:
            raise ValueError("名字不能为空")
        return stripped

    @field_validator("appearance")
    @classmethod
    def _limit_appearance(cls, value: dict[str, str]) -> dict[str, str]:
        """部件 key 与 value 都是短字符串，最多 16 个部件。"""
        if len(value) > 16:
            raise ValueError("appearance 部件数量过多")
        for key, part in value.items():
            if not key or len(key) > 32 or len(part) > 64:
                raise ValueError("appearance 的键值长度不合法")
        return value


class PetStateOut(BaseModel):
    """宠物状态：五项属性 + 结算时间 + 接种保护截止时间。"""

    model_config = ConfigDict(from_attributes=True)

    hunger: int
    cleanliness: int
    mood: int
    health: int
    intimacy: int
    settled_at: UTCDatetime
    vaccine_protected_until: UTCDatetime | None = None


class PetOut(BaseModel):
    """宠物详情（创建、当前宠物接口）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_user_id: int
    name: str
    species: str
    gender: str
    birthday: date | None = None
    appearance: dict[str, str]
    worn_items: dict[str, str]
    appearance_kind: str
    state: PetStateOut | None = None
    is_current: bool = False
    created_at: UTCDatetime


class PetListItem(BaseModel):
    """宠物列表项。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    species: str
    appearance: dict[str, str]
    is_current: bool = False


__all__ = [
    "Species",
    "Gender",
    "AppearanceKind",
    "PetCreateRequest",
    "PetStateOut",
    "PetOut",
    "PetListItem",
]
