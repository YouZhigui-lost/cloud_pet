"""宠物接口：列表、当前宠物、创建宠物。

后续接口（本阶段不实现，仅约定路径）：`POST /pets/{id}/actions`（照顾动作）。
"""

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from app.core.deps import DB, CurrentUser
from app.core.response import ApiResponse, ok
from app.schemas.pet import PetCreateRequest, PetListItem, PetOut
from app.services.pet_service import PetService

router = APIRouter(prefix="/pets", tags=["pets"])


@router.get("", response_model=ApiResponse[list[PetListItem]], summary="当前用户的宠物列表")
def list_pets(request: Request, db: DB, user: CurrentUser) -> JSONResponse:
    """宠物列表（最多 2 条，不分页），每项含 id、name、species、appearance、is_current。"""
    return ok(PetService(db).list_pets(user), request=request)


@router.get("/current", response_model=ApiResponse[PetOut], summary="当前宠物（含状态）")
def get_current_pet(request: Request, db: DB, user: CurrentUser) -> JSONResponse:
    """当前宠物；没有宠物时返回 HTTP 404 与 code 40401。"""
    return ok(PetService(db).get_current(user), request=request)


@router.post(
    "",
    response_model=ApiResponse[PetOut],
    status_code=status.HTTP_201_CREATED,
    summary="创建宠物（含初始状态）",
)
def create_pet(request: Request, db: DB, user: CurrentUser, body: PetCreateRequest) -> JSONResponse:
    """创建宠物；若用户无当前宠物则同时设为当前宠物。已有一只时返回 409 / 40901。"""
    return ok(
        PetService(db).create(user, body),
        request=request,
        status_code=status.HTTP_201_CREATED,
    )
