"""Logging utilities for agent operations."""

import logging
import time
from typing import Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class AgentLoggingHandler:
    """Custom callback handler for detailed agent operation logging."""

    def __init__(self, agent_name: str):
        """Initialize the logging handler."""
        self.agent_name = agent_name
        self.start_time: float = 0.0
        self.total_tokens_in: int = 0
        self.total_tokens_out: int = 0
        self.current_agent: str | None = None
        self._data_chunk_count: int = 0

    def __call__(self, **kwargs: Any) -> None:
        """Handle callback events with detailed logging."""
        event_type = kwargs.get("event_type", "unknown")

        if event_type == "agent_start":
            self._log_agent_start(kwargs)
        elif event_type == "agent_result":
            self._log_agent_result(kwargs)
        elif event_type == "tool_start":
            self._log_tool_start(kwargs)
        elif event_type == "tool_result":
            self._log_tool_result(kwargs)
        elif event_type == "handoff":
            self._log_handoff(kwargs)
        elif event_type == "data":
            self._log_data_stream(kwargs)
        elif event_type == "error":
            self._log_error(kwargs)

    def _log_agent_start(self, kwargs: dict[str, Any]) -> None:
        """Log agent invocation start."""
        self.start_time = time.time()
        self.current_agent = kwargs.get("agent_name", "Unknown")

        logger.info(
            f"🚀 AGENT INVOKED: {self.current_agent}",
            extra={
                "agent_name": self.current_agent,
                "timestamp": self.start_time,
                "event": "agent_invocation",
            },
        )

    def _log_agent_result(self, kwargs: dict[str, Any]) -> None:
        """Log agent completion with token usage."""
        result = kwargs.get("result")
        if not result:
            return

        # Extract token usage
        metrics = getattr(result, "metrics", None)
        if metrics:
            tokens_in = getattr(metrics, "input_tokens", 0)
            tokens_out = getattr(metrics, "output_tokens", 0)
            self.total_tokens_in += tokens_in
            self.total_tokens_out += tokens_out
        else:
            tokens_in = tokens_out = 0

        execution_time = getattr(result, "execution_time", 0)

        logger.info(
            f"✅ AGENT COMPLETED: {self.current_agent} | "
            f"Tokens: {tokens_in}→{tokens_out} | Time: {execution_time:.2f}s",
            extra={
                "agent_name": self.current_agent,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "execution_time": execution_time,
                "total_tokens_in": self.total_tokens_in,
                "total_tokens_out": self.total_tokens_out,
                "event": "agent_completion",
            },
        )

    def _log_tool_start(self, kwargs: dict[str, Any]) -> None:
        """Log tool execution start."""
        tool_name = kwargs.get("tool_name", "Unknown")
        tool_id = kwargs.get("tool_id", "Unknown")

        logger.info(
            f"🔧 TOOL START: {tool_name} ({tool_id})",
            extra={
                "agent_name": self.current_agent,
                "tool_name": tool_name,
                "tool_id": tool_id,
                "event": "tool_start",
            },
        )

    def _log_tool_result(self, kwargs: dict[str, Any]) -> None:
        """Log tool execution result."""
        tool_name = kwargs.get("tool_name", "Unknown")
        success = kwargs.get("success", False)

        status = "✅ SUCCESS" if success else "❌ FAILED"
        logger.info(
            f"🔧 TOOL {status}: {tool_name}",
            extra={
                "agent_name": self.current_agent,
                "tool_name": tool_name,
                "success": success,
                "event": "tool_completion",
            },
        )

    def _log_handoff(self, kwargs: dict[str, Any]) -> None:
        """Log agent handoff."""
        from_agent = kwargs.get("from_agent", "Unknown")
        to_agent = kwargs.get("to_agent", "Unknown")

        logger.info(
            f"🔄 HANDOFF: {from_agent} → {to_agent}",
            extra={
                "from_agent": from_agent,
                "to_agent": to_agent,
                "event": "agent_handoff",
            },
        )

    def _log_data_stream(self, kwargs: dict[str, Any]) -> None:
        """Log data streaming (optional, to reduce noise)."""
        # Only log data streams every 10 chunks to reduce noise
        data_chunk = kwargs.get("data", "")
        if hasattr(self, "_data_chunk_count"):
            self._data_chunk_count += 1
        else:
            self._data_chunk_count = 0

        if self._data_chunk_count % 10 == 0:
            logger.debug(
                f"📡 STREAMING: {len(data_chunk)} chars",
                extra={
                    "agent_name": self.current_agent,
                    "chunk_size": len(data_chunk),
                    "event": "data_stream",
                },
            )

    def _log_error(self, kwargs: dict[str, Any]) -> None:
        """Log errors."""
        error_msg = kwargs.get("error", "Unknown error")
        logger.error(
            f"❌ ERROR in {self.current_agent}: {error_msg}",
            extra={
                "agent_name": self.current_agent,
                "error": error_msg,
                "event": "error",
            },
        )

    def get_summary(self) -> dict[str, Any]:
        """Get execution summary."""
        total_time = time.time() - self.start_time if self.start_time else 0

        return {
            "agent_name": self.agent_name,
            "total_execution_time": total_time,
            "total_tokens_in": self.total_tokens_in,
            "total_tokens_out": self.total_tokens_out,
            "agents_invoked": getattr(self, "agents_invoked", []),
            "tools_used": getattr(self, "tools_used", []),
        }
