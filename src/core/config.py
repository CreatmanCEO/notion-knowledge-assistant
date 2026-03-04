"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Telegram
    telegram_bot_token: SecretStr = Field(..., description="Telegram Bot API token")

    # OpenAI
    openai_api_key: SecretStr = Field(..., description="OpenAI API key")
    openai_model: str = Field(default="gpt-4o-mini", description="OpenAI model to use")
    openai_max_tokens: int = Field(default=2000, description="Max tokens in response")
    openai_temperature: float = Field(default=0.7, description="Model temperature")

    # Notion
    notion_api_key: SecretStr = Field(..., description="Notion API key")
    notion_database_id: str = Field(..., description="Notion database ID")
    notion_api_version: str = Field(default="2022-06-28", description="Notion API version")

    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO", description="Logging level"
    )

    # Cache
    cache_ttl: int = Field(default=300, description="Cache TTL in seconds")
    cache_max_size: int = Field(default=100, description="Maximum cache entries")

    # Rate limiting
    rate_limit_requests: int = Field(default=30, description="Max requests per period")
    rate_limit_period: int = Field(default=60, description="Rate limit period in seconds")

    # Search settings
    fuzzy_match_threshold: int = Field(
        default=70, description="Minimum fuzzy match score (0-100)"
    )
    max_search_results: int = Field(default=5, description="Maximum search results to return")

    @property
    def telegram_token(self) -> str:
        """Get Telegram token as string."""
        return self.telegram_bot_token.get_secret_value()

    @property
    def openai_key(self) -> str:
        """Get OpenAI key as string."""
        return self.openai_api_key.get_secret_value()

    @property
    def notion_key(self) -> str:
        """Get Notion key as string."""
        return self.notion_api_key.get_secret_value()


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
