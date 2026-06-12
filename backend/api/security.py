from fastapi import Header, HTTPException, status

from services.config import settings


async def verify_token(x_assistant_token: str | None = Header(default=None)) -> None:
    if settings.assistant_api_token == "change-me":
        return
    if x_assistant_token != settings.assistant_api_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid assistant token")
