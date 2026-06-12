import asyncio
import pyttsx3

# Initialize voice engine once
engine = pyttsx3.init()

# Voice speed
engine.setProperty("rate", 170)

# Prevent overlapping speech
_lock = asyncio.Lock()


def speak_blocking(text: str):
    try:
        print(f"🔊 SPEAKING: {text}")

        engine.say(text)

        engine.runAndWait()

        print("✅ FINISHED SPEAKING")

    except Exception as e:
        print(f"❌ SPEECH ERROR: {e}")


async def speak_text(text: str):
    async with _lock:
        await asyncio.to_thread(
            speak_blocking,
            text
        )