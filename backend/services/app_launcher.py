import logging
import os
import platform
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

APP_CONFIG = {
    "chrome": {
        "label": "Google Chrome",
        "aliases": ["chrome", "google chrome"],
        "paths": [
            r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
            r"C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"
        ],
        "command": "chrome.exe"
    },
    "edge": {
        "label": "Microsoft Edge",
        "aliases": ["edge", "microsoft edge"],
        "paths": [
            r"C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
            r"C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"
        ],
        "command": "msedge.exe"
    },
    "firefox": {
        "label": "Mozilla Firefox",
        "aliases": ["firefox", "mozilla firefox"],
        "paths": [
            r"C:\\Program Files\\Mozilla Firefox\\firefox.exe",
            r"C:\\Program Files (x86)\\Mozilla Firefox\\firefox.exe"
        ],
        "command": "firefox.exe"
    },
    "vscode": {
        "label": "Visual Studio Code",
        "aliases": ["vscode", "visual studio code", "code"],
        "paths": [
            r"C:\\Program Files\\Microsoft VS Code\\Code.exe",
            r"C:\\Program Files (x86)\\Microsoft VS Code\\Code.exe",
            str(Path.home() / r"AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe")
        ],
        "command": "Code.exe"
    },
    "notepad": {
        "label": "Notepad",
        "aliases": ["notepad"],
        "paths": [r"C:\\Windows\\system32\\notepad.exe"],
        "command": "notepad.exe"
    },
    "calculator": {
        "label": "Calculator",
        "aliases": ["calculator", "calc"],
        "paths": [r"C:\\Windows\\system32\\calc.exe"],
        "command": "calc.exe"
    },
    "paint": {
        "label": "Paint",
        "aliases": ["paint", "mspaint"],
        "paths": [r"C:\\Windows\\system32\\mspaint.exe"],
        "command": "mspaint.exe"
    },
    "explorer": {
        "label": "File Explorer",
        "aliases": ["file explorer", "explorer"],
        "paths": [r"C:\\Windows\\explorer.exe"],
        "command": "explorer.exe"
    },
    "task_manager": {
        "label": "Task Manager",
        "aliases": ["task manager", "taskmgr"],
        "paths": [r"C:\\Windows\\system32\\Taskmgr.exe"],
        "command": "taskmgr.exe"
    },
    "cmd": {
        "label": "Command Prompt",
        "aliases": ["command prompt", "cmd"],
        "paths": [r"C:\\Windows\\system32\\cmd.exe"],
        "command": "cmd.exe"
    },
    "powershell": {
        "label": "PowerShell",
        "aliases": ["powershell", "power shell"],
        "paths": [r"C:\\Windows\\system32\\WindowsPowerShell\\v1.0\\powershell.exe"],
        "command": "powershell.exe"
    },
    "spotify": {
        "label": "Spotify",
        "aliases": ["spotify"],
        "paths": [
            str(Path.home() / r"AppData\\Roaming\\Spotify\\Spotify.exe"),
            r"C:\\Program Files\\Spotify\\Spotify.exe",
            r"C:\\Program Files (x86)\\Spotify\\Spotify.exe"
        ],
        "command": "Spotify.exe"
    },
    "discord": {
        "label": "Discord",
        "aliases": ["discord"],
        "paths": [
            str(Path.home() / r"AppData\\Local\\Discord\\app-0.0.0\\Discord.exe"),
            str(Path.home() / r"AppData\\Local\\Discord\\app-1.0.9000\\Discord.exe"),
            str(Path.home() / r"AppData\\Local\\Discord\\app-1.0.9001\\Discord.exe"),
            str(Path.home() / r"AppData\\Local\\Discord\\app-1.0.9002\\Discord.exe")
        ],
        "command": "Discord.exe"
    },
    "whatsapp": {
        "label": "WhatsApp Desktop",
        "aliases": ["whatsapp", "whatsapp desktop"],
        "paths": [
            str(Path.home() / r"AppData\\Local\\WhatsApp\\WhatsApp.exe"),
            str(Path.home() / r"AppData\\Local\\WhatsAppDesktop\\WhatsApp.exe")
        ],
        "command": "WhatsApp.exe"
    },
    "telegram": {
        "label": "Telegram Desktop",
        "aliases": ["telegram", "telegram desktop"],
        "paths": [str(Path.home() / r"AppData\\Roaming\\Telegram Desktop\\Telegram.exe")],
        "command": "Telegram.exe"
    }
}

APP_ALIASES = {}
for key, config in APP_CONFIG.items():
    for alias in config["aliases"]:
        APP_ALIASES[alias] = key
    APP_ALIASES[key] = key

LAUNCH_COMMANDS = ["open", "launch", "start", "run"]


def _normalize_name(app_name: str) -> str:
    return app_name.strip().lower()


def get_app_key_from_text(text: str) -> str | None:
    normalized = text.strip().lower()
    for alias, key in APP_ALIASES.items():
        if alias in normalized:
            for verb in LAUNCH_COMMANDS:
                if f"{verb} {alias}" in normalized or f"{verb} {alias}" in normalized:
                    return key
            if alias == normalized:
                return key
    return None


def get_app_path(app_name: str) -> str | None:
    key = _normalize_name(app_name)
    if key not in APP_CONFIG:
        return None

    config = APP_CONFIG[key]
    for candidate in config.get("paths", []):
        path = Path(candidate).expanduser()
        if path.exists():
            return str(path)

    command = config.get("command")
    if command:
        found = shutil.which(command)
        if found:
            return found

    return None


def detect_installed_apps() -> dict[str, str]:
    installed = {}
    for key in APP_CONFIG:
        path = get_app_path(key)
        if path:
            installed[key] = path
    return installed


def _launch_path(path: str) -> None:
    if platform.system().lower() != "windows":
        raise RuntimeError("App launcher is supported only on Windows.")

    if path.lower().endswith(".exe") or path.lower().endswith(".lnk"):
        subprocess.Popen([path], shell=False)
    else:
        os.startfile(path)


def open_app(app_name: str) -> dict:
    key = _normalize_name(app_name)
    if key not in APP_CONFIG:
        message = "Application not recognized. Use a supported app name."
        logger.warning(message)
        return {
            "success": False,
            "message": message,
            "app": app_name
        }

    if platform.system().lower() != "windows":
        message = f"{APP_CONFIG[key]['label']} can only be launched on Windows systems."
        logger.warning(message)
        return {
            "success": False,
            "message": message,
            "app": key
        }

    app_path = get_app_path(key)
    if not app_path:
        message = f"{APP_CONFIG[key]['label']} is not installed on this system."
        logger.info("LAUNCH FAILURE | %s | %s", APP_CONFIG[key]["label"], message)
        return {
            "success": False,
            "message": message,
            "app": key
        }

    try:
        _launch_path(app_path)
        message = f"Opening {APP_CONFIG[key]['label']}"
        logger.info("LAUNCH SUCCESS | %s | %s", APP_CONFIG[key]["label"], datetime.utcnow().isoformat())
        return {
            "success": True,
            "message": message,
            "app": key,
            "path": app_path
        }
    except Exception as error:
        message = f"Unable to open {APP_CONFIG[key]['label']}: {error}"
        logger.error("LAUNCH ERROR | %s | %s", APP_CONFIG[key]["label"], error)
        return {
            "success": False,
            "message": message,
            "app": key,
            "error": str(error)
        }
