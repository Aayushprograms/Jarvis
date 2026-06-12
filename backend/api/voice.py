from fastapi import APIRouter
from pydantic import BaseModel
import pyttsx3
import asyncio
import logging
from typing import Optional

from voice.wakeword import start_wake_listener, stop_wake_listener
from voice.clap_detector import start_clap_detector, stop_clap_detector

router = APIRouter()

logger = logging.getLogger(__name__)

# -------------------------
# TTS ENGINE SETUP
# -------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 170)


class SpeakRequest(BaseModel):
    text: str


# -------------------------
# CORE SPEECH FUNCTION
# -------------------------
def speak_text(text: str):
    try:
        engine.say(text)
        engine.runAndWait()
        logger.info("SPOKEN: %s", text)
    except Exception as e:
        logger.exception("SPEECH ERROR: %s", e)


# -------------------------
# Voice/wake control state
# -------------------------
state = {
    "wake_word": False,
    "clap_detection": False,
    "listening": False,
    "sensitivity": "medium",
    "microphone_active": False,
    "last_event": None,
}


def _activation_callback(**kwargs):
    # Called by wakeword or clap detector when activation detected
    source = kwargs.get('source', 'unknown')
    label = kwargs.get('label') or kwargs.get('kind') or 'activation'
    confidence = kwargs.get('confidence', 0.0)
    timestamp = kwargs.get('timestamp')

    logger.info('[ACTIVATION] Source=%s Label=%s Confidence=%.2f Timestamp=%s', source, label, float(confidence), timestamp)
    # Update runtime state for health checks and frontend
    try:
        state['last_event'] = {"source": source, "label": label, "confidence": float(confidence), "timestamp": timestamp}
        state['listening'] = True
    except Exception:
        logger.exception('Failed to update activation state')

    # user-visible prints
    if source == 'clap' or source == 'clap_detector' or source == 'clap':
        print('CLAP DETECTED')
    else:
        print('WAKE WORD DETECTED')

    # Play activation sound / speak acknowledgement
    try:
        loop = asyncio.get_event_loop()
        loop.run_in_executor(None, speak_text, 'Listening')
    except Exception:
        logger.exception('Activation speak failed')


# -------------------------
# API ENDPOINTS
# -------------------------


@router.post('/speak')
async def speak(req: SpeakRequest):
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, speak_text, req.text)
    return {"status": "speaking", "text": req.text}


@router.get('/status')
async def voice_status():
    return {
        "wake_word": state['wake_word'],
        "clap_detection": state['clap_detection'],
        "listening": state['listening']
    }


@router.post('/toggle-wakeword')
async def toggle_wakeword(enabled: Optional[bool] = None):
    # If enabled is None, toggle
    if enabled is None:
        enabled = not state['wake_word']

    if enabled and not state['wake_word']:
        start_wake_listener(callback=_activation_callback, sensitivity=state['sensitivity'])
        state['wake_word'] = True
        logger.info('Wake word enabled')
    elif not enabled and state['wake_word']:
        stop_wake_listener()
        state['wake_word'] = False
        logger.info('Wake word disabled')

    return {"wake_word": state['wake_word']}


@router.post('/toggle-clap')
async def toggle_clap(enabled: Optional[bool] = None, double: Optional[bool] = False):
    if enabled is None:
        enabled = not state['clap_detection']

    if enabled and not state['clap_detection']:
        start_clap_detector(callback=_activation_callback, sensitivity=state['sensitivity'], double_clap=double)
        state['clap_detection'] = True
        logger.info('Clap detection enabled (double=%s)', double)
    elif not enabled and state['clap_detection']:
        stop_clap_detector()
        state['clap_detection'] = False
        logger.info('Clap detection disabled')

    return {"clap_detection": state['clap_detection']}


@router.post('/sensitivity')
async def set_sensitivity(level: dict):
    # Expect body like {"sensitivity": "low"}
    level_val = level.get('sensitivity')
    if level_val not in ('low', 'medium', 'high'):
        return {"success": False, "error": "Invalid sensitivity"}
    state['sensitivity'] = level_val
    return {"success": True, "sensitivity": state['sensitivity']}


@router.post('/simulate')
async def simulate_activation(payload: dict):
    # Payload: {"type": "wake"|"clap", "label": "jarvis"}
    t = payload.get('type')
    label = payload.get('label') or ("jarvis" if t == 'wake' else 'clap')
    if t == 'wake':
        _activation_callback(source='simulate_wake', label=label, confidence=0.9, timestamp=None)
        return {"simulated": "wake"}
    if t == 'clap':
        _activation_callback(source='simulate_clap', label=label, confidence=0.9, timestamp=None)
        return {"simulated": "clap"}
    return {"error": "unknown type"}