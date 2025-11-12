"""AWS Documentation research tools."""

from strands import ToolContext, tool


@tool(context=True)
def search_aws_docs(search_phrase: str, tool_context: ToolContext) -> str:
    """
    Search AWS documentation for information about AWS services and concepts.

    Args:
        search_phrase: The search phrase to find in AWS documentation
        tool_context: Tool context for accessing configuration

    Returns:
        Formatted AWS documentation search results
    """
    try:
        # Use the AWS Documentation MCP server
        from awslabs_aws_documentation_mcp_server import search_documentation

        results = search_documentation(search_phrase=search_phrase, limit=5)

        if not results:
            return f"No results found for '{search_phrase}' in AWS documentation."

        # Format results
        formatted_results = []
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "No URL")
            context = result.get("context", "No context available")

            formatted_results.append(f"""
{i}. {title}
   URL: {url}
   Context: {context}
""")

        return f"AWS Documentation search results for '{search_phrase}':\n" + "\n".join(
            formatted_results
        )

    except Exception as e:
        return f"Error searching AWS documentation: {str(e)}"


@tool(context=True)
def get_aws_doc_content(url: str, tool_context: ToolContext) -> str:
    """
    Get the full content of an AWS documentation page.

    Args:
        url: The URL of the AWS documentation page
        tool_context: Tool context for accessing configuration

    Returns:
        The content of the AWS documentation page as markdown
    """
    try:
        # Use the AWS Documentation MCP server to read content
        from awslabs_aws_documentation_mcp_server import read_documentation

        content = read_documentation(url=url)

        if content.get("error"):
            return f"Error reading AWS documentation: {content['error']}"

        return f"AWS Documentation Content from {url}:\n\n{content['content']}"

    except Exception as e:
        return f"Error reading AWS documentation: {str(e)}"


def _format_recommendation_category(recommendations: list, category_name: str) -> list:
    """Format a category of recommendations."""
    category_recs = [r for r in recommendations if r.get("type") == category_name]
    if not category_recs:
        return []

    formatted = [f"{category_name} Pages:"]
    for rec in category_recs[:3]:
        formatted.append(
            f"  - {rec.get('title', 'No title')}: {rec.get('url', 'No URL')}"
        )
    return formatted


@tool(context=True)
def get_aws_doc_recommendations(url: str, tool_context: ToolContext) -> str:
    """
    Get recommended related AWS documentation pages.

    Args:
        url: The URL of the AWS documentation page
        tool_context: Tool context for accessing configuration

    Returns:
        Recommended AWS documentation pages
    """
    try:
        # Use the AWS Documentation MCP server to get recommendations
        from awslabs_aws_documentation_mcp_server import recommend

        recommendations = recommend(url=url)

        if not recommendations:
            return f"No recommendations found for {url}"

        # Format recommendations by category
        formatted_recommendations: list[str] = []

        # Process each category
        categories = ["Highly Rated", "New", "Similar", "Journey"]
        for category in categories:
            category_formatted = _format_recommendation_category(
                recommendations, category
            )
            if category_formatted:
                if formatted_recommendations:  # Add newline between categories
                    formatted_recommendations.append("")
                formatted_recommendations.extend(category_formatted)

        return f"Recommended AWS Documentation for {url}:\n" + "\n".join(
            formatted_recommendations
        )

    except Exception as e:
        return f"Error getting AWS documentation recommendations: {str(e)}"
