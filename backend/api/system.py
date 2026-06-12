from fastapi import APIRouter

from services.system_stats import get_system_stats

router = APIRouter()


@router.get("/system/stats")
async def system_stats():
    return get_system_stats()
