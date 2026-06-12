from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from services.screenshot import capture_screen
from api.chat import router as chat_router
from api.voice import router as voice_router
import api.voice as voice_api
from api.system import router as system_router
from api.weather import router as weather_router
from api.mode import router as mode_router
from api.apps import router as apps_router
from api.websites import router as websites_router

from database.db import init_db
from services.app_launcher import get_app_key_from_text, open_app
from services.website_launcher import get_website_key_from_text, open_website
from services.config import settings
from services.logger import configure_logging
from api.search import router as search_router

import json
import re
from pathlib import Path

# =====================================
# MODE SYSTEM
# =====================================

MODE_STATE_PATH = Path(__file__).resolve().parent.parent / "data" / "mode_state.json"

MODES = {
    "teacher": {
        "label": "Teacher Mode",
        "icon": "🧑‍🏫",
        "color": "#8B5CF6",
        "description": "Explain concepts clearly and patiently, using examples and structured guidance."
    },
    "friendly": {
        "label": "Friendly Mode",
        "icon": "😎",
        "color": "#14B8A6",
        "description": "Keep things warm, conversational, and easygoing for casual chat."
    },
    "professional": {
        "label": "Professional Mode",
        "icon": "💼",
        "color": "#0EA5E9",
        "description": "Use formal, concise language and keep the tone polished and business-ready."
    },
    "developer": {
        "label": "Developer Mode",
        "icon": "🚀",
        "color": "#F97316",
        "description": "Focus on technical details, code examples, and debugging help."
    },
    "fun": {
        "label": "Fun Mode",
        "icon": "🎮",
        "color": "#EC4899",
        "description": "Add playful energy, jokes, and creative flair to your responses."
    },
}

active_mode = "friendly"


def _ensure_mode_state_path():
    if not MODE_STATE_PATH.parent.exists():
        MODE_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)


def load_active_mode():
    global active_mode
    try:
        if MODE_STATE_PATH.exists():
            payload = json.loads(MODE_STATE_PATH.read_text(encoding="utf-8"))
            saved_mode = payload.get("active_mode")
            if saved_mode in MODES:
                active_mode = saved_mode
    except Exception:
        active_mode = "friendly"

    if active_mode not in MODES:
        active_mode = "friendly"


def save_active_mode():
    _ensure_mode_state_path()
    MODE_STATE_PATH.write_text(json.dumps({"active_mode": active_mode}, indent=2), encoding="utf-8")


def get_current_mode_payload():
    return {
        "key": active_mode,
        "icon": MODES[active_mode]["icon"],
        "label": MODES[active_mode]["label"],
        "color": MODES[active_mode]["color"],
        "description": MODES[active_mode]["description"],
    }


def set_active_mode(mode_key: str):
    global active_mode
    normalized = mode_key.lower().strip()
    if normalized not in MODES:
        raise HTTPException(status_code=400, detail=f"Mode '{mode_key}' not found.")
    active_mode = normalized
    save_active_mode()
    return get_current_mode_payload()


def interpret_command(text: str):
    normalized = text.lower().strip()
    print("COMMAND RECEIVED:", normalized)


    # =========================
    # HELP COMMANDS
    # =========================

    if re.search(
        r"(what modes are available|available modes|what modes do you have)",
        normalized
    ):
        return {
            "intent": "help",
            "message": "Available modes are Teacher, Friendly, Professional, Developer, and Fun.",
            "modes": [
                {"key": key, **value}
                for key, value in MODES.items()
            ]
        }

    # =========================
    # WEBSITE COMMANDS
    # =========================

    website_key = get_website_key_from_text(normalized)

    if website_key:

        launch_result = open_website(website_key)

        return {
            "intent": "website_launch",
            "website": website_key,
            "success": launch_result.get("success", False),
            "message": launch_result.get(
                "message",
                "Unable to handle website launch."
            ),
            "details": launch_result
        }

    # =========================
    # SCREENSHOT COMMANDS
    # =========================

    screenshot_commands = [
        "analyze my screen",
        "what is on my screen",
        "what's on my screen",
        "describe my screen",
        "take screenshot",
        "check my screen",
        "look at my screen"
    ]

    if any(cmd in normalized for cmd in screenshot_commands):
        print("SCREENSHOT COMMAND DETECTED")

        return {
            "intent": "screenshot",
            "message": "Analyzing screen..."
        }
   
    # =========================
    # APP COMMANDS
    # =========================

    app_key = get_app_key_from_text(normalized)

    if app_key:

        launch_result = open_app(app_key)

        return {
            "intent": "app_launch",
            "app": app_key,
            "success": launch_result.get("success", False),
            "message": launch_result.get(
                "message",
                "Unable to handle app launch."
            ),
            "details": launch_result
        }

    # =========================
    # MODE COMMANDS
    # =========================

    for mode_key in MODES:

        if re.search(
            rf"(switch to|activate|enable|set .* to)\s+{mode_key}",
            normalized
        ):
            return {
                "intent": "mode_switch",
                "mode": mode_key,
                "payload": set_active_mode(mode_key)
            }

    return {
        "intent": "none",
        "message": "No mode command detected."
    }


# =====================================
# INITIALIZATION
# =====================================

configure_logging()
init_db()

# =====================================
# FASTAPI APP
# =====================================

app = FastAPI(
    title="JARVIS Assistant API (Ollama)",
    version="2.0.0"
)
app.include_router(search_router)

# =====================================
# CORS
# =====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================
# ROUTERS
# =====================================

app.include_router(chat_router)
app.include_router(voice_router)
app.include_router(system_router)
app.include_router(weather_router)
app.include_router(mode_router)
app.include_router(apps_router)
app.include_router(websites_router)
app.include_router(search_router)


@app.on_event("startup")
async def startup():
    load_active_mode()

    # Attempt to start wakeword and clap detectors automatically
    try:
        from voice.wakeword import start_wake_listener
        from voice.clap_detector import start_clap_detector

        # Start services using the activation callback from the voice API
        try:
            start_wake_listener(callback=voice_api._activation_callback)
            print('Wake Word Engine Started')
        except Exception:
            import logging as _logging
            _logging.getLogger(__name__).exception('Failed to start wake listener')

        # determine actual running state of wake listener
        try:
            import voice.wakeword as _ww
            voice_api.state['wake_word'] = bool(getattr(_ww, 'listener', None) and getattr(_ww.listener, '_running', False))
        except Exception:
            voice_api.state['wake_word'] = False

        try:
            start_clap_detector(callback=voice_api._activation_callback)
            print('Clap Detector Started')
        except Exception:
            import logging as _logging
            _logging.getLogger(__name__).exception('Failed to start clap detector')

        # determine actual running state of clap detector
        try:
            import voice.clap_detector as _cd
            voice_api.state['clap_detection'] = bool(getattr(_cd, 'detector', None) and getattr(_cd.detector, '_running', False))
        except Exception:
            voice_api.state['clap_detection'] = False

        # Microphone detection — try sounddevice then pyaudio
        mic_active = False
        try:
            import sounddevice as sd
            try:
                dev = sd.query_devices(kind='input')
                mic_name = dev.get('name') if isinstance(dev, dict) else str(dev)
                print('Microphone Initialized')
                voice_api.state['microphone_active'] = True
                mic_active = True
            except Exception:
                pass
        except Exception:
            try:
                import pyaudio
                pa = pyaudio.PyAudio()
                try:
                    info = pa.get_default_input_device_info()
                    print('Microphone Initialized')
                    voice_api.state['microphone_active'] = True
                    mic_active = True
                except Exception:
                    pass
            except Exception:
                pass

        if mic_active:
            print('Microphone Connected')
            print('Listening for Activation')
        else:
            print('Microphone not available; activation listeners may be limited')

    except Exception:
        import logging as _logging
        _logging.getLogger(__name__).exception('Error during activation system startup')


@app.get("/mode/current")
async def mode_current():
    return get_current_mode_payload()


@app.get("/mode/available")
async def mode_available():
    return [
        {"key": key, **value}
        for key, value in MODES.items()
    ]


@app.post("/mode/select")
async def mode_select(selection: dict):
    mode_key = selection.get("mode")
    if not mode_key:
        raise HTTPException(status_code=400, detail="Missing 'mode' in request body.")
    return set_active_mode(mode_key)


@app.post("/voice/command")
async def voice_command(command: dict):
    text = command.get("text", "")
    print("VOICE REQUEST:", command)
    if not text:
        raise HTTPException(status_code=400, detail="Missing 'text' in request body.")
    result = interpret_command(text)
    print("RESULT:", result)
    if result["intent"] == "mode_switch":
        return {
            "intent": result["intent"],
            "message": f"Mode changed to {result['payload']['label']}.",
            "mode": result["payload"]
        }
    if result["intent"] == "app_launch":
        return {
            "intent": result["intent"],
            "message": result["message"],
            "success": result.get("success", False),
            "app": result.get("app"),
            "details": result.get("details")
        }
    if result["intent"] == "website_launch":
        return {
            "intent": result["intent"],
            "message": result["message"],
            "success": result.get("success", False),
            "website": result.get("website"),
            "details": result.get("details")
        }
    if result["intent"] == "help":
        return {
            "intent": result["intent"],
            "message": result["message"],
            "modes": result["modes"]
        }

    if result["intent"] == "screenshot":
        try:
            image_path = capture_screen()

            return {
                "intent": "screenshot",
                "message": "Screenshot captured successfully.",
                "image": image_path
            }

        except Exception as e:
            return {
                "intent": "screenshot",
                "message": f"Screenshot failed: {str(e)}"
            }

    return {
        "intent": result["intent"],
        "message": result["message"]
    }


@app.get("/help/modes")
async def help_modes():
    return {
        "title": "JARVIS Modes",
        "description": "Use mode switching to change JARVIS' tone and behavior instantly.",
        "first_time": not MODE_STATE_PATH.exists(),
        "examples": [
            "Switch to teacher mode",
            "Activate friendly mode",
            "Enable developer mode",
            "What modes are available?"
        ],
        "modes": [
            {"key": key, **value}
            for key, value in MODES.items()
        ]
    }


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
async def health():
    return {
        "status": "online",
        "core": "ollama-active",
        "active_mode": get_current_mode_payload()
    }


@app.get('/voice/status')
async def voice_status():
    # Mirror internal voice API state into a simple health payload
    try:
        st = voice_api.state
        return {
            "wakeword_running": bool(st.get('wake_word', False)),
            "clap_running": bool(st.get('clap_detection', False)),
            "microphone_active": bool(st.get('microphone_active', False)),
            "last_event": st.get('last_event')
        }
    except Exception:
        return {"wakeword_running": False, "clap_running": False, "microphone_active": False}


@app.get('/api/voice/status')
async def voice_status_alias():
    return await voice_status()
