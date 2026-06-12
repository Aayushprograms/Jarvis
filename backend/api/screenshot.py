# api/screenshot.py

from fastapi import APIRouter

from services.screenshot import capture_screen
from services.vision import analyze_screenshot

router = APIRouter()

@router.get("/screenshot/analyze")
async def analyze():

    image = capture_screen()

    result = await analyze_screenshot(image)

    return {
        "analysis": result
    }