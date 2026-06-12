from fastapi import APIRouter
from pydantic import BaseModel

from services.mode_manager import (
    get_current_mode,
    set_current_mode
)

router = APIRouter(
    prefix="/mode",
    tags=["Mode"]
)


class ModeRequest(BaseModel):
    mode: str


@router.get("")
async def current_mode():

    return {
        "mode": get_current_mode()
    }


@router.post("")
async def change_mode(req: ModeRequest):

    success = set_current_mode(
        req.mode
    )

    return {
        "success": success,
        "mode": get_current_mode()
    }