from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.app_launcher import open_app

router = APIRouter(prefix="/apps", tags=["Apps"])


class AppRequest(BaseModel):
    app: str


@router.post("/open")
async def open_app_route(request: AppRequest):
    result = open_app(request.app)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])
    return result
