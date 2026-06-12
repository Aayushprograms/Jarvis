from fastapi import APIRouter

from pydantic import BaseModel

from services.search import google_search


router = APIRouter()


class SearchRequest(BaseModel):

    query: str


@router.post("/search")
async def search(req: SearchRequest):

    results = await google_search(
        req.query
    )

    return {
        "results": results
    }