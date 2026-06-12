import logging
import webbrowser
from datetime import datetime

logger = logging.getLogger(__name__)

WEBSITES = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "github": "https://github.com",
    "linkedin": "https://www.linkedin.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chat.openai.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "x": "https://x.com",
    "twitter": "https://x.com",
    "reddit": "https://www.reddit.com",
    "stackoverflow": "https://stackoverflow.com",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.com",
    "spotify": "https://open.spotify.com",
    "whatsapp": "https://web.whatsapp.com",
    "googledrive": "https://drive.google.com",
    "googlemaps": "https://maps.google.com",
    "googlecalendar": "https://calendar.google.com",
}

SITE_ALIASES = {
    "google": "google",
    "youtube": "youtube",
    "github": "github",
    "linkedin": "linkedin",
    "gmail": "gmail",
    "chat gpt": "chatgpt",
    "chatgpt": "chatgpt",
    "openai": "chatgpt",
    "instagram": "instagram",
    "facebook": "facebook",
    "x": "x",
    "twitter": "twitter",
    "reddit": "reddit",
    "stack overflow": "stackoverflow",
    "stackoverflow": "stackoverflow",
    "netflix": "netflix",
    "amazon": "amazon",
    "spotify": "spotify",
    "whatsapp": "whatsapp",
    "whatsapp web": "whatsapp",
    "google drive": "googledrive",
    "drive": "googledrive",
    "google maps": "googlemaps",
    "maps": "googlemaps",
    "google calendar": "googlecalendar",
    "calendar": "googlecalendar",
}

LAUNCH_COMMANDS = ["open", "launch", "visit", "go to"]


def _normalize_text(text: str) -> str:
    return text.strip().lower()


def get_website_key_from_text(text: str) -> str | None:
    normalized = _normalize_text(text)

    for alias, key in SITE_ALIASES.items():
        if alias in normalized:
            for verb in LAUNCH_COMMANDS:
                if f"{verb} {alias}" in normalized:
                    return key
            if alias == normalized:
                return key

    return None


def get_supported_websites() -> dict[str, str]:
    return WEBSITES.copy()


def open_website(site_name: str) -> dict:
    key = _normalize_text(site_name)

    if key not in WEBSITES:
        message = "That website is not currently supported."
        logger.warning("WEBSITE NOT FOUND | %s | %s", site_name, message)
        return {
            "success": False,
            "website": site_name,
            "message": message
        }

    url = WEBSITES[key]

    try:
        webbrowser.open(url, new=1)
        label = key.replace("googledrive", "Google Drive").replace("googlemaps", "Google Maps").replace("googlecalendar", "Google Calendar").replace("stackoverflow", "Stack Overflow").replace("whatsapp", "WhatsApp Web").title()
        if key == "chatgpt":
            label = "ChatGPT"
        elif key == "x":
            label = "X"
        elif key == "spotify":
            label = "Spotify Web"
        elif key == "gmail":
            label = "Gmail"

        message = f"Opening {label}"
        logger.info("WEBSITE LAUNCH SUCCESS | %s | %s | %s", key, url, datetime.utcnow().isoformat())
        return {
            "success": True,
            "website": key,
            "message": message,
            "url": url
        }
    except Exception as error:
        message = f"Unable to open website: {error}"
        logger.error("WEBSITE LAUNCH ERROR | %s | %s | %s", key, url, error)
        return {
            "success": False,
            "website": key,
            "message": message,
            "error": str(error)
        }
