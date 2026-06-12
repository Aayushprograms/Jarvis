from fastapi import APIRouter
from pydantic import BaseModel
from services.ai import complete_chat

router = APIRouter()

class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        print("CHAT REQUEST:", request.message)

        ai_response = await complete_chat(request.message)

        print("AI RESPONSE:", ai_response)

        return {
            "reply": ai_response,
            "response": ai_response
        }

    except Exception as e:
        print("CHAT ERROR:", str(e))

        return {
            "reply": f"Server Error: {str(e)}",
            "response": f"Server Error: {str(e)}"
        }
