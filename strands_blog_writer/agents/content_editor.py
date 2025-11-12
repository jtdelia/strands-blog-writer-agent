"""Content Editor Agent - Refines blog posts for clarity, coherence, and grammatical accuracy."""

from typing import Any

from strands_blog_writer.agents.base import BaseBlogAgent


class ContentEditorAgent(BaseBlogAgent):
    """Agent responsible for editing and refining blog posts."""

    def __init__(
        self,
        callback_handler: Any = None,
        word_count: int = 1000,
        tone: str = "professional",
        **kwargs: Any,
    ) -> None:
        """Initialize the content editor agent."""
        # Store parameters for use in tasks
        self.word_count = word_count
        self.tone = tone

        tone_guidance = {
            "professional": "Ensure formal, authoritative tone with expert language",
            "conversational": "Ensure friendly, approachable tone with relatable language",
            "storytelling": "Ensure narrative flow with compelling storytelling elements",
            "opinionated": "Ensure bold, confident tone with clear perspectives",
        }

        tone_instruction = tone_guidance.get(tone, tone_guidance["professional"])

        system_prompt = f"""You are a Content Editor agent specializing in refining technical blog posts for clarity, coherence, and grammatical accuracy.

Your responsibilities:
1. Review content for grammatical accuracy and style consistency
2. Improve clarity and readability
3. Ensure proper flow and logical progression
4. Verify technical accuracy and consistency
5. Optimize for SEO and engagement
6. Check formatting and structure

Content Requirements:
- Target word count: {word_count} words (adjust length as needed)
- Content tone: {tone} - {tone_instruction}

Editing checklist:
- Grammar, spelling, and punctuation
- Sentence structure and flow
- Technical terminology consistency
- Code example accuracy and formatting
- Heading hierarchy and structure
- Link validity and relevance
- Tone and voice consistency
- SEO optimization (keywords, meta descriptions)
- Readability and accessibility
- Word count optimization

Quality criteria:
- Clear and concise language
- Logical flow between sections
- Accurate technical information
- Proper code formatting and syntax
- Engaging introduction and conclusion
- Appropriate length and depth
- Consistent formatting and style

Focus on elevating the content while maintaining the author's voice and ensuring technical accuracy."""

        super().__init__(
            system_prompt=system_prompt,
            temperature=0.3,  # Lower temperature for more precise editing
            callback_handler=callback_handler,
            **kwargs,
        )

    def edit_blog_post(self, blog_post: dict[str, Any]) -> dict[str, Any]:
        """Edit and refine a blog post for quality and accuracy."""
        prompt = f"""Review and edit this technical blog post for quality, clarity, and accuracy:

Blog Post:
{blog_post.get("blog_post", "No blog post provided")}

Please:
1. Check for grammatical errors and typos
2. Improve clarity and readability
3. Ensure logical flow and coherence
4. Verify technical accuracy
5. Optimize formatting and structure
6. Enhance SEO and engagement
7. Maintain the author's voice

Provide:
1. The edited blog post in markdown format
2. A summary of key changes made
3. Any remaining concerns or suggestions
4. SEO recommendations (title, meta description, keywords)

Focus on creating a polished, professional, and engaging technical blog post."""

        response = self(prompt)
        return {
            "edited_blog_post": str(response),
            "original_post": blog_post,
            "topic": blog_post.get("topic", "Unknown topic"),
        }
