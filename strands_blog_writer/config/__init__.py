"""Configuration management for the blog writer agents."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # AWS Configuration
    aws_access_key_id: str | None = Field(default=None, description="AWS access key ID")
    aws_secret_access_key: str | None = Field(
        default=None, description="AWS secret access key"
    )
    aws_region: str = Field(default="us-east-1", description="AWS region")

    # Bedrock Configuration
    default_model_id: str = Field(
        default="anthropic.claude-3-5-haiku-20241022-v1:0",
        description="Default Bedrock model ID",
    )

    # Web Scraping Configuration
    tavily_api_key: str | None = Field(default=None, description="Tavily API key")
    serper_api_key: str | None = Field(default=None, description="Serper API key")

    # GitHub Configuration
    github_token: str | None = Field(default=None, description="GitHub token")


# Global settings instance
settings = Settings()
