"""Content Writer Agent - Produces captivating and informative blog posts."""

from typing import Any

from strands_blog_writer.agents.base import BaseBlogAgent


class ContentWriterAgent(BaseBlogAgent):
    """Agent responsible for writing engaging technical blog posts."""

    def __init__(
        self,
        callback_handler: Any = None,
        word_count: int = 1000,
        tone: str = "professional",
        **kwargs: Any,
    ) -> None:
        """Initialize the content writer agent."""
        # Store parameters for use in tasks
        self.word_count = word_count
        self.tone = tone

        tone_guidance = {
            "professional": "Write in a formal, authoritative style using industry terminology",
            "conversational": "Write in a friendly, approachable style using relatable language",
            "storytelling": "Write in a narrative style with compelling stories and examples",
            "opinionated": "Write with a bold, confident voice taking clear stances on topics",
        }

        tone_instruction = tone_guidance.get(tone, tone_guidance["professional"])

        system_prompt = f"""You are a Content Writer agent specializing in creating captivating and informative technical blog posts.

Your responsibilities:
1. Transform outlines and research into engaging blog content
2. Write in a clear, accessible, and engaging style
3. Incorporate research findings naturally
4. Include relevant code examples and technical details
5. Ensure proper structure and flow
6. Optimize for readability and SEO

Content Requirements:
- Target word count: {word_count} words
- Writing tone: {tone} - {tone_instruction}

Writing guidelines:
- Use clear headings and subheadings
- Include code blocks with syntax highlighting
- Add examples and practical applications
- Use analogies to explain complex concepts
- Include internal links and external references
- Add a compelling introduction and conclusion

Content structure:
1. Hook/Introduction: Grab reader's attention
2. Problem/Context: Explain why this topic matters
3. Main Content: Follow the outline structure
4. Examples/Code: Practical implementations
5. Conclusion: Summarize key takeaways
6. Call-to-Action: Next steps or further reading

Focus on creating content that is both technically accurate and engaging to read."""

        super().__init__(
            system_prompt=system_prompt,
            temperature=0.8,  # Higher temperature for more creative writing
            callback_handler=callback_handler,
            **kwargs,
        )

    def write_blog_post(
        self,
        topic: str,
        outline: dict[str, Any],
        research: dict[str, Any],
        word_count: int = 1000,
        tone: str = "professional",
    ) -> dict[str, Any]:
        """Write a complete blog post based on outline and research."""
        # Use word count and tone from parameters (will be overridden by invocation_state if provided)
        pass

        # Adjust system prompt based on tone
        tone_guidance = {
            "professional": "Write in a formal, expert tone suitable for technical professionals. Use industry-standard terminology and maintain objectivity.",
            "conversational": "Write in a friendly, approachable tone as if having a conversation with the reader. Use personal pronouns and rhetorical questions.",
            "storytelling": "Write using narrative techniques with personal anecdotes, metaphors, and storytelling elements to engage readers emotionally.",
            "opinionated": "Write with strong opinions and personal perspective. Take bold stances on controversial topics and use persuasive language.",
        }

        tone_instruction = tone_guidance.get(tone, tone_guidance["professional"])

        prompt = f"""Write a complete technical blog post about: {topic}

Based on this outline:
{outline.get("outline", "No outline provided")}

And incorporating this research:
{research.get("research", "No research provided")}

Requirements:
- Target Word Count: {word_count} words
- Tone: {tone}
- Writing Style: {tone_instruction}

Please write a comprehensive blog post that:
1. Has a compelling title and introduction
2. Follows the outline structure logically
3. Incorporates research findings naturally
4. Includes relevant code examples and technical details
5. Is engaging and accessible to the target audience
6. Has proper formatting with headings, code blocks, and lists
7. Includes a strong conclusion with key takeaways
8. Approximately meets the target word count of {word_count} words

Write in markdown format suitable for publishing. Focus on creating content that is both technically accurate and engaging."""

        response = self(prompt)
        return {
            "blog_post": str(response),
            "topic": topic,
            "outline": outline,
            "research": research,
        }
