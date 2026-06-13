from fastapi import APIRouter
from pydantic import BaseModel

from services.ai import complete_chat
from services.screenshot import capture_screen

from database.memory import save_conversation

from services.memory_engine import process_memory
from services.memory_extractor import extract_memory

from services.mode_manager import (
    set_current_mode,
    get_current_mode
)

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat(request: ChatRequest):

    try:

        print("CHAT REQUEST:", request.message)

        message = request.message.strip()
        message_lower = message.lower()

        # =====================================
        # SCREENSHOT COMMANDS
        # =====================================

        screenshot_commands = [
            "analyze my screen",
            "what is on my screen",
            "what's on my screen",
            "describe my screen",
            "take screenshot",
            "check my screen",
            "look at my screen"
        ]

        if any(cmd in message_lower for cmd in screenshot_commands):

            print("SCREENSHOT COMMAND DETECTED")

            try:

                image_path = capture_screen()

                ai_response = await complete_chat(
                    "Describe everything visible in this screenshot.",
                    image_path=image_path
                )

                return {
                    "reply": ai_response,
                    "response": ai_response,
                    "image": image_path,
                    "mode": get_current_mode()
                }

            except Exception as e:

                return {
                    "reply": f"Screenshot failed: {str(e)}",
                    "response": f"Screenshot failed: {str(e)}"
                }

        # =====================================
        # MODE SWITCHING COMMANDS
        # =====================================

        mode_commands = {
            "teacher": [
                "teacher mode",
                "switch to teacher",
                "change to teacher",
                "be my teacher"
            ],
            "coding": [
                "coding mode",
                "switch to coding",
                "change to coding",
                "developer mode"
            ],
            "friendly": [
                "friendly mode",
                "friend mode",
                "switch to friendly",
                "be my friend"
            ],
            "productivity": [
                "productivity mode",
                "switch to productivity"
            ],
            "interview": [
                "interview mode",
                "switch to interview"
            ],
            "research": [
                "research mode",
                "switch to research"
            ],
            "jarvis": [
                "jarvis mode",
                "normal mode",
                "default mode"
            ]
        }

        for mode, phrases in mode_commands.items():

            if any(
                phrase in message_lower
                for phrase in phrases
            ):

                success = set_current_mode(mode)

                if success:

                    reply = f"{mode.capitalize()} Mode activated."

                    print("MODE CHANGED:", mode)

                    return {
                        "reply": reply,
                        "response": reply,
                        "mode": mode
                    }

                return {
                    "reply": "Unable to change mode.",
                    "response": "Unable to change mode."
                }

        # =====================================
        # MEMORY EXTRACTION
        # =====================================

        try:
            extract_memory(message)

        except Exception as e:
            print(
                "MEMORY EXTRACT ERROR:",
                str(e)
            )

        try:
            process_memory(message)

        except Exception as e:
            print(
                "MEMORY PROCESS ERROR:",
                str(e)
            )

        # =====================================
        # AI RESPONSE
        # =====================================

        ai_response = await complete_chat(message)

        print("AI RESPONSE:", ai_response)

        # =====================================
        # SAVE CONVERSATION
        # =====================================

        save_conversation(
            message,
            ai_response
        )

        return {
            "reply": ai_response,
            "response": ai_response,
            "mode": get_current_mode()
        }

    except Exception as e:

        print(
            "CHAT ERROR:",
            str(e)
        )

        return {
            "reply": f"Server Error: {str(e)}",
            "response": f"Server Error: {str(e)}"
        }