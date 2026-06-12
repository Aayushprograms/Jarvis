from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.website_launcher import open_website, get_supported_websites

router = APIRouter(prefix="/websites", tags=["Websites"])


class WebsiteRequest(BaseModel):
    website: str


@router.post("/open")
async def open_website_route(request: WebsiteRequest):
    result = open_website(request.website)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])
    return result


@router.get("/supported")
async def supported_websites():
    return {"websites": get_supported_websites()}
