"""Base configuration for all blog writer agents."""

from typing import Any

from strands import Agent
from strands.models import BedrockModel

from strands_blog_writer.config import settings


class BaseBlogAgent(Agent):
    """Base class for all blog writer agents with common configuration."""

    def __init__(
        self,
        model_id: str | None = None,
        temperature: float = 0.7,
        callback_handler: Any = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the base agent with Bedrock configuration."""
        # Use provided model_id or default from settings
        bedrock_model = BedrockModel(
            model_id=model_id or settings.default_model_id,
            region_name=settings.aws_region,
            temperature=temperature,
            boto_session=None,  # Will use default credential chain
        )

        super().__init__(
            model=bedrock_model, callback_handler=callback_handler, **kwargs
        )

    def get_shared_state(self) -> dict[str, Any]:
        """Get shared state for agent coordination."""
        return {
            "aws_region": settings.aws_region,
            "tavily_api_key": settings.tavily_api_key,
            "serper_api_key": settings.serper_api_key,
            "github_token": settings.github_token,
        }
