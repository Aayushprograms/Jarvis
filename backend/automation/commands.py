import os
import subprocess
import webbrowser
from pathlib import Path

import pyautogui

from database.memory import save_command

DANGEROUS = {"shutdown", "restart"}


def _open_app(app: str) -> dict:
    apps = {
        "chrome": "chrome",
        "vscode": "code",
        "spotify": "spotify",
    }
    key = app.lower().strip()
    if key not in apps:
        return {"status": "blocked", "message": f"Application '{app}' is not allowlisted."}
    subprocess.Popen([apps[key]], shell=True)
    return {"status": "launched", "target": key}


def execute_command(command: str, argument: str | None = None, confirm: bool = False) -> dict:
    normalized = command.lower().strip()
    if normalized in DANGEROUS and not confirm:
        return {"status": "confirmation_required", "command": normalized}

    save_command(normalized, argument)

    if normalized == "open_app" and argument:
        return _open_app(argument)
    if normalized == "open_youtube":
        webbrowser.open("https://www.youtube.com")
        return {"status": "opened", "target": "youtube"}
    if normalized == "search_google" and argument:
        webbrowser.open(f"https://www.google.com/search?q={argument.replace(' ', '+')}")
        return {"status": "searched", "query": argument}
    if normalized == "open_path" and argument:
        path = Path(argument).expanduser().resolve()
        if not path.exists():
            return {"status": "not_found", "path": str(path)}
        os.startfile(path)
        return {"status": "opened", "path": str(path)}
    if normalized == "screenshot":
        target = Path.cwd() / "screenshots"
        target.mkdir(exist_ok=True)
        file_path = target / "jarvis-screenshot.png"
        pyautogui.screenshot(str(file_path))
        return {"status": "captured", "path": str(file_path)}
    if normalized == "volume_up":
        pyautogui.press("volumeup")
        return {"status": "volume_up"}
    if normalized == "volume_down":
        pyautogui.press("volumedown")
        return {"status": "volume_down"}
    if normalized == "shutdown":
        subprocess.Popen(["shutdown", "/s", "/t", "30"])
        return {"status": "shutdown_scheduled"}
    if normalized == "restart":
        subprocess.Popen(["shutdown", "/r", "/t", "30"])
        return {"status": "restart_scheduled"}

    return {"status": "unknown_command", "allowed": sorted(["open_app", "open_youtube", "search_google", "open_path", "screenshot", "volume_up", "volume_down", "shutdown", "restart"])}
