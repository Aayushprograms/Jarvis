from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ChatResponse(BaseModel):
    reply: str


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)


class CommandRequest(BaseModel):
    command: str = Field(min_length=1, max_length=200)
    argument: str | None = Field(default=None, max_length=500)
    confirm: bool = False


class ListenResponse(BaseModel):
    wake_word_detected: bool
    transcript: str | None = None
    status: str
