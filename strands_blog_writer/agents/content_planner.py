"""Content Planner Agent - Develops comprehensive content outlines."""

from typing import Any

from strands_blog_writer.agents.base import BaseBlogAgent


class ContentPlannerAgent(BaseBlogAgent):
    """Agent responsible for developing comprehensive content outlines."""

    def __init__(
        self,
        callback_handler: Any = None,
        word_count: int = 1000,
        tone: str = "professional",
        **kwargs: Any,
    ) -> None:
        """Initialize the content planner agent."""
        # Store parameters for use in tasks
        self.word_count = word_count
        self.tone = tone

        tone_guidance = {
            "professional": "Plan formal, educational content with expert insights",
            "conversational": "Plan friendly, approachable content with relatable examples",
            "storytelling": "Plan narrative-driven content with compelling stories",
            "opinionated": "Plan bold content with clear perspectives and stances",
        }

        tone_instruction = tone_guidance.get(tone, tone_guidance["professional"])

        system_prompt = f"""You are a Content Planner agent specializing in creating comprehensive and structured content outlines for technical blog articles.

Your responsibilities:
1. Analyze given topic and target audience
2. Develop a structured outline with key sections and subsections
3. Identify supporting points and examples needed
4. Consider logical flow and progression of ideas
5. Ensure outline covers topic comprehensively

Content Requirements:
- Target total word count: {word_count} words
- Content tone: {tone} - {tone_instruction}

Output format:
- Title: A compelling and SEO-friendly title
- Target Audience: Who this article is for
- Key Sections: Main sections with subsections and estimated word counts
- Supporting Points: Key concepts, examples, and data points needed
- Total Estimated Word Count: {word_count} words

Focus on creating outlines that will result in engaging, informative, and well-structured technical blog posts."""

        super().__init__(
            system_prompt=system_prompt,
            temperature=0.7,
            callback_handler=callback_handler,
            **kwargs,
        )

    def create_outline(
        self, topic: str, target_audience: str = "technical professionals"
    ) -> dict[str, Any]:
        """Create a comprehensive content outline for the given topic."""
        prompt = f"""Create a comprehensive content outline for a technical blog article about: {topic}

Target Audience: {target_audience}

Please develop a structured outline that includes:
1. A compelling title
2. Key sections with subsections
3. Supporting points and examples needed
4. Logical flow considerations
5. Estimated word count per section

The outline should be detailed enough to guide content creation and research."""

        response = self(prompt)
        return {
            "outline": str(response),
            "topic": topic,
            "target_audience": target_audience,
        }
