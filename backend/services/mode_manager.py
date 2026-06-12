from database.settings import (
    set_setting,
    get_setting
)

AVAILABLE_MODES = [
    "jarvis",
    "teacher",
    "coding",
    "friendly",
    "productivity",
    "interview",
    "research"
]


def get_current_mode():

    mode = get_setting("current_mode")

    if mode:
        return mode

    return "jarvis"


def set_current_mode(mode: str):

    mode = mode.lower()

    if mode not in AVAILABLE_MODES:
        return False

    set_setting(
        "current_mode",
        mode
    )

    return True