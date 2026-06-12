import pvporcupine

from services.config import settings


def create_wake_word_engine():
    if not settings.porcupine_access_key:
        return None
    return pvporcupine.create(access_key=settings.porcupine_access_key, keywords=["jarvis"])
