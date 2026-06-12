from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"
    serper_api_key: str = ""
    ollama_host: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2"
    ollama_num_predict: int = 100
    ollama_temperature: float = 0.25
    ollama_keep_alive: str = "10m"
    realtime_direct_news_enabled: bool = True
    realtime_fast_facts_enabled: bool = True
    realtime_search_enabled: bool = True
    realtime_search_mode: str = "always"
    realtime_search_result_limit: int = 5
    realtime_search_timeout_seconds: int = 5
    realtime_search_cache_seconds: int = 300

    openweather_api_key: str | None = None
    weather_city: str = "New York"

    assistant_api_token: str = "change-me"

    porcupine_access_key: str | None = None

    elevenlabs_api_key: str | None = None
    elevenlabs_voice_id: str | None = None

    database_url: str = "sqlite:///./jarvis.db"

    allowed_origins_raw: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="ALLOWED_ORIGINS"
    )

    whisper_model_size: str = "base"

    voice_record_seconds: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def allowed_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.allowed_origins_raw.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
