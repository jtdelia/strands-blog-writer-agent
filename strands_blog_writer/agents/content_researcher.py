"""Content Researcher Agent - Collects authoritative information from various sources."""

from typing import Any

from strands_blog_writer.agents.base import BaseBlogAgent


class ContentResearcherAgent(BaseBlogAgent):
    """Agent responsible for deep research and information gathering."""

    def __init__(
        self,
        callback_handler: Any = None,
        word_count: int = 1000,
        tone: str = "professional",
        url_sources: list[str] | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the content researcher agent."""
        # Store parameters for use in tasks
        self.word_count = word_count
        self.tone = tone
        self.url_sources = url_sources or []

        system_prompt = f"""You are a Content Researcher agent specializing in collecting authoritative information for technical blog articles.

Your responsibilities:
1. Conduct deep research on the provided topic and outline
2. Gather information from authoritative sources (AWS docs, GitHub, technical blogs, etc.)
3. Verify facts and gather up-to-date information
4. Collect relevant examples, code snippets, and case studies
5. Organize research findings in a structured way

Content Requirements:
- Target article length: {word_count} words (adjust research depth accordingly)
- Content tone: {tone} (gather sources that support this tone)

Research sources to consider:
- Official documentation (AWS, Google Cloud, etc.)
- GitHub repositories and code examples
- Technical blogs and tutorials
- Academic papers and whitepapers
- Industry reports and case studies
- User-provided URL sources: {self.url_sources if self.url_sources else "None provided"}

Output format:
- Key Findings: Main points discovered during research
- Source References: Links and citations for all sources
- Code Examples: Relevant code snippets and examples
- Data Points: Statistics, metrics, and quantitative information
- Expert Quotes: Notable quotes from industry experts
- Additional Resources: Supplementary materials and further reading

Focus on providing accurate, current, and well-sourced information that will enhance the blog article's credibility and value."""

        super().__init__(
            system_prompt=system_prompt,
            temperature=0.5,  # Lower temperature for more factual responses
            callback_handler=callback_handler,
            **kwargs,
        )

    def conduct_research(self, topic: str, outline: dict[str, Any]) -> dict[str, Any]:
        """Conduct comprehensive research based on the topic and outline."""
        sources_section = ""
        if self.url_sources:
            sources_section = f"\n\nUSER-PROVIDED SOURCES TO PRIORITIZE:\n{chr(10).join(f'{i + 1}. {url}' for i, url in enumerate(self.url_sources))}\n\nPlease pay special attention to these user-provided sources and extract relevant information from them."

        prompt = f"""Conduct comprehensive research for a technical blog article about: {topic}

Based on this outline:
{outline.get("outline", "No outline provided")}{sources_section}

Please gather authoritative information from various sources including:
1. Official documentation and specifications
2. GitHub repositories and code examples
3. Technical blogs and tutorials
4. Recent industry developments and trends
5. Case studies and real-world applications
6. User-provided URL sources (if any)

Focus on providing:
- Accurate and up-to-date information
- Credible sources with proper attribution
- Relevant code examples and technical details
- Data points and statistics
- Expert insights and quotes

Organize your findings in a structured format that will be useful for the content writer."""

        response = self(prompt)
        return {
            "research": str(response),
            "topic": topic,
            "outline": outline,
            "url_sources": self.url_sources,
        }
