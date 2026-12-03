from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "TruthTrack"
    APP_ENV: str = "development"
    DEBUG: bool = True
    DEMO_MODE: bool = True

    DATABASE_URL: str = "sqlite:///./truthtrack.db"
    SECRET_KEY: str = "truthtrack-dev-secret-key-change-in-production-9f8e7d6c5b4a"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"

    GOOGLE_FACTCHECK_API_KEY: str = ""
    NEWS_API_KEY: str = ""
    SEARCH_API_KEY: str = ""
    SEARCH_API_ENGINE_ID: str = ""
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"

    RATE_LIMIT_PER_MINUTE: int = 90
    MAX_UPLOAD_SIZE_MB: int = 10

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    def provider_status(self) -> dict:
        google_fc = bool(self.GOOGLE_FACTCHECK_API_KEY.strip())
        news_api = bool(self.NEWS_API_KEY.strip())
        search_api = bool(self.SEARCH_API_KEY.strip() and self.SEARCH_API_ENGINE_ID.strip())
        llm_api = bool(self.LLM_API_KEY.strip())
        any_external = google_fc or news_api or search_api or llm_api
        return {
            "demo_mode": self.DEMO_MODE or not any_external,
            "providers": {
                "google_factcheck": {
                    "configured": google_fc,
                    "mode": "live" if google_fc else "local_corpus",
                    "description": "Google Fact Check Tools API"
                    if google_fc
                    else "Local verified fact-check corpus (set GOOGLE_FACTCHECK_API_KEY for live lookup)",
                },
                "news_provider": {
                    "configured": news_api,
                    "mode": "live" if news_api else "local_corpus",
                    "description": "NewsAPI live discovery"
                    if news_api
                    else "Curated local news & sample explorer dataset (set NEWS_API_KEY for live feeds)",
                },
                "search_provider": {
                    "configured": search_api,
                    "mode": "live" if search_api else "local_corpus",
                    "description": "Configurable web search API"
                    if search_api
                    else "Local primary-source evidence index (set SEARCH_API_KEY & SEARCH_API_ENGINE_ID for live web search)",
                },
                "llm_provider": {
                    "configured": llm_api,
                    "mode": "live" if llm_api else "local_nlp",
                    "description": f"LLM ({self.LLM_MODEL})"
                    if llm_api
                    else "Local NLP heuristic + TF-IDF semantic comparator (set LLM_API_KEY for LLM synthesis)",
                },
            },
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
