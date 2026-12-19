"""用户相关的请求 / 响应模型。"""

from pydantic import BaseModel, Field

from app.schemas.auth import UserOut

__all__ = ["UserOut", "SwitchCurrentPetRequest", "CurrentPetOut"]


class SwitchCurrentPetRequest(BaseModel):
    """切换当前宠物。"""

    pet_id: int = Field(gt=0)


class CurrentPetOut(BaseModel):
    """切换后的结果。"""

    current_pet_id: int
