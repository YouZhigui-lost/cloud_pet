"""用户接口：当前用户信息、切换当前宠物。

后续接口（本阶段不实现，仅约定路径）：`DELETE /users/me`（注销）。
"""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.core.deps import DB, CurrentUser
from app.core.response import ApiResponse, ok
from app.schemas.auth import UserOut
from app.schemas.user import CurrentPetOut, SwitchCurrentPetRequest
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=ApiResponse[UserOut], summary="获取当前用户信息")
def get_me(request: Request, db: DB, user: CurrentUser) -> JSONResponse:
    """返回当前用户（游客与正式账号均可）。"""
    return ok(UserService(db).get_me(user), request=request)


@router.put(
    "/me/current-pet",
    response_model=ApiResponse[CurrentPetOut],
    summary="切换当前宠物",
)
def switch_current_pet(
    request: Request, db: DB, user: CurrentUser, body: SwitchCurrentPetRequest
) -> JSONResponse:
    """把当前宠物切换为 `pet_id`；宠物不属于当前用户时返回 40300。"""
    current_pet_id = UserService(db).switch_current_pet(user, body.pet_id)
    return ok(CurrentPetOut(current_pet_id=current_pet_id), request=request)
