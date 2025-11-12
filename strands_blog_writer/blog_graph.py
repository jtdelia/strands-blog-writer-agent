"""Blog Writer Graph - Orchestrates the blog creation workflow using Graph pattern."""

from typing import Any

from strands.multiagent.graph import Graph, GraphBuilder

from strands_blog_writer.agents import (
    ContentEditorAgent,
    ContentPlannerAgent,
    ContentResearcherAgent,
    ContentWriterAgent,
)
from strands_blog_writer.config import settings

# from strands_blog_writer.utils import AgentLoggingHandler


class BlogWriterGraph:
    """Graph-based orchestration for blog writing workflow."""

    def __init__(
        self,
        model_id: str | None = None,
        max_executions: int = 10,
        timeout_seconds: int = 600,
        word_count: int = 1000,
        tone: str = "professional",
        url_sources: list[str] | None = None,
    ):
        """Initialize the blog writer graph."""
        self.model_id = model_id or settings.default_model_id
        self.max_executions = max_executions
        self.timeout_seconds = timeout_seconds
        self.word_count = word_count
        self.tone = tone
        self.url_sources = url_sources or []

        # Initialize logging handler
        # self.logging_handler = AgentLoggingHandler("BlogWriterGraph")
        self.logging_handler = None

        # Initialize agents with logging and parameters
        self.planner = ContentPlannerAgent(
            model_id=self.model_id,
            callback_handler=self.logging_handler,
            word_count=self.word_count,
            tone=self.tone,
        )
        self.researcher = ContentResearcherAgent(
            model_id=self.model_id,
            callback_handler=self.logging_handler,
            word_count=self.word_count,
            tone=self.tone,
            url_sources=self.url_sources,
        )
        self.writer = ContentWriterAgent(
            model_id=self.model_id,
            callback_handler=self.logging_handler,
            word_count=self.word_count,
            tone=self.tone,
        )
        self.editor = ContentEditorAgent(
            model_id=self.model_id,
            callback_handler=self.logging_handler,
            word_count=self.word_count,
            tone=self.tone,
        )

        # Build the graph
        self.graph = self._build_graph()

    def _get_tone_guidance(self) -> str:
        """Get tone-specific writing guidance."""
        tone_guidance = {
            "professional": """
            Writing Style: Professional and authoritative
            - Use formal language and industry terminology
            - Focus on expertise, accuracy, and credibility
            - Provide data-driven insights and evidence
            - Maintain a serious, educational tone
            - Emphasize best practices and standards
            """,
            "conversational": """
            Writing Style: Conversational and approachable
            - Use friendly, relatable language
            - Include questions to engage readers
            - Use personal anecdotes and examples
            - Write as if explaining to a colleague
            - Keep sentences shorter and more direct
            """,
            "storytelling": """
            Writing Style: Narrative and compelling
            - Begin with a hook or story
            - Use narrative structure (beginning, middle, end)
            - Include characters or scenarios
            - Build suspense and curiosity
            - End with a clear moral or takeaway
            """,
            "opinionated": """
            Writing Style: Bold and perspective-driven
            - Take a clear stance on the topic
            - Use strong, confident language
            - Challenge conventional wisdom
            - Provide unique insights and predictions
            - Acknowledge counterarguments but refute them
            """,
        }
        return tone_guidance.get(self.tone, tone_guidance["professional"])

    def _build_graph(self) -> Graph:
        """Build the blog writer workflow graph."""
        builder = GraphBuilder()

        # Add nodes
        builder.add_node(self.planner, "planner")
        builder.add_node(self.researcher, "researcher")
        builder.add_node(self.writer, "writer")
        builder.add_node(self.editor, "editor")

        # Define workflow edges
        builder.add_edge("planner", "researcher")
        builder.add_edge("researcher", "writer")
        builder.add_edge("writer", "editor")

        # Set entry point
        builder.set_entry_point("planner")

        # Configure execution limits
        builder.set_max_node_executions(self.max_executions)
        builder.set_execution_timeout(self.timeout_seconds)

        return builder.build()

    def create_blog_post(
        self,
        topic: str,
        target_audience: str = "technical professionals",
        word_count: int = 1000,
        tone: str = "professional",
        invocation_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a complete blog post using the graph workflow."""

        # Prepare the task with context
        # Note: Each agent will receive this task and should focus on their specific role
        task = f"""Topic: {topic}

Target Audience: {target_audience}
Target Word Count: {word_count} words
Tone: {tone}

Goal: Create a polished, publication-ready technical blog post in markdown format."""

        # Get shared state from configuration
        shared_state = invocation_state or {}
        if not shared_state:
            shared_state = {
                "aws_region": settings.aws_region,
                "tavily_api_key": settings.tavily_api_key,
                "serper_api_key": settings.serper_api_key,
                "github_token": settings.github_token,
            }

        # Add word count and tone to shared state for agents to use
        shared_state["word_count"] = word_count
        shared_state["tone"] = tone

        # Execute the graph
        result = self.graph(task, invocation_state=shared_state)

        # Extract final results
        final_result = {
            "status": str(result.status),
            "execution_time": result.execution_time,
            "topic": topic,
            "target_audience": target_audience,
            "execution_order": [node.node_id for node in result.execution_order],
        }

        # Extract results from each node
        if "planner" in result.results:
            final_result["outline"] = str(result.results["planner"])

        if "researcher" in result.results:
            final_result["research"] = str(result.results["researcher"])

        if "writer" in result.results:
            final_result["blog_post"] = str(result.results["writer"])

        if "editor" in result.results:
            final_result["edited_blog_post"] = str(result.results["editor"])

        # Add metrics
        final_result["metrics"] = {
            "total_nodes": result.total_nodes,
            "completed_nodes": result.completed_nodes,
            "failed_nodes": result.failed_nodes,
            "accumulated_usage": result.accumulated_usage,
        }

        return final_result

    async def create_blog_post_async(
        self,
        topic: str,
        target_audience: str = "technical professionals",
        word_count: int = 1000,
        tone: str = "professional",
        invocation_state: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a blog post asynchronously."""
        # Prepare the task with context
        # Note: Each agent will receive this task and should focus on their specific role
        task = f"""Topic: {topic}

Target Audience: {target_audience}
Target Word Count: {word_count} words
Tone: {tone}

Goal: Create a polished, publication-ready technical blog post in markdown format."""

        shared_state = invocation_state or {}
        if not shared_state:
            shared_state = {
                "aws_region": settings.aws_region,
                "tavily_api_key": settings.tavily_api_key,
                "serper_api_key": settings.serper_api_key,
                "github_token": settings.github_token,
            }

        # Add word count and tone to shared state for agents to use
        shared_state["word_count"] = word_count
        shared_state["tone"] = tone

        result = await self.graph.invoke_async(task, invocation_state=shared_state)

        # Process results (same as synchronous version)
        final_result = {
            "status": str(result.status),
            "execution_time": result.execution_time,
            "topic": topic,
            "target_audience": target_audience,
            "execution_order": [node.node_id for node in result.execution_order],
        }

        if "planner" in result.results:
            final_result["outline"] = str(result.results["planner"].result)

        if "researcher" in result.results:
            final_result["research"] = str(result.results["researcher"].result)

        if "writer" in result.results:
            final_result["blog_post"] = str(result.results["writer"].result)

        if "editor" in result.results:
            final_result["edited_blog_post"] = str(result.results["editor"].result)

        final_result["metrics"] = {
            "total_nodes": result.total_nodes,
            "completed_nodes": result.completed_nodes,
            "failed_nodes": result.failed_nodes,
            "accumulated_usage": result.accumulated_usage,
        }

        return final_result
