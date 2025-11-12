"""Web scraping tools using Tavily and SerperAPI."""

import httpx
from strands import ToolContext, tool


@tool(context=True)
def search_tavily(query: str, tool_context: ToolContext) -> str:
    """
    Search the web using Tavily API for comprehensive research results.

    Args:
        query: The search query to research
        tool_context: Tool context for accessing configuration

    Returns:
        Formatted search results with content and citations
    """
    api_key = tool_context.invocation_state.get("tavily_api_key")
    if not api_key:
        return "Error: Tavily API key not configured. Please set TAVILY_API_KEY in your environment."

    try:
        # Tavily API endpoint
        url = "https://api.tavily.com/search"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "query": query,
            "search_depth": "advanced",
            "include_answer": True,
            "include_raw_content": True,
            "max_results": 10,
            "include_domains": [],  # Search all domains
            "exclude_domains": [],  # Don't exclude any domains
        }

        with httpx.Client(timeout=30) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()

            data = response.json()

            # Format results
            formatted_results = []

            if data.get("answer"):
                formatted_results.append(f"AI Answer: {data['answer']}")

            for result in data.get("results", [])[:5]:
                title = result.get("title", "No title")
                url = result.get("url", "No URL")
                content = result.get("content", "No content")
                score = result.get("score", 0)

                # Truncate content for readability
                if len(content) > 500:
                    content = content[:500] + "..."

                formatted_results.append(f"""
Title: {title}
URL: {url}
Score: {score}
Content: {content}
---
""")

            return f"Tavily search results for '{query}':\n\n" + "\n".join(
                formatted_results
            )

    except Exception as e:
        return f"Error searching with Tavily: {str(e)}"


@tool(context=True)
def search_serper(query: str, tool_context: ToolContext) -> str:
    """
    Search Google using SerperAPI for fast and accurate search results.

    Args:
        query: The search query to research
        tool_context: Tool context for accessing configuration

    Returns:
        Formatted Google search results with titles, snippets, and links
    """
    api_key = tool_context.invocation_state.get("serper_api_key")
    if not api_key:
        return "Error: SerperAPI key not configured. Please set SERPER_API_KEY in your environment."

    try:
        # SerperAPI endpoint
        url = "https://google.serper.dev/search"

        headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}

        payload = {
            "q": query,
            "num": 10,  # Number of results
            "hl": "en",  # Language
            "gl": "us",  # Geographic location
        }

        with httpx.Client(timeout=30) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()

            data = response.json()

            # Format results
            formatted_results = []

            # Organic results
            for result in data.get("organic", [])[:5]:
                title = result.get("title", "No title")
                link = result.get("link", "No link")
                snippet = result.get("snippet", "No snippet")

                formatted_results.append(f"""
Title: {title}
Link: {link}
Snippet: {snippet}
---
""")

            # Knowledge graph if available
            if data.get("knowledgeGraph"):
                kg = data["knowledgeGraph"]
                formatted_results.append(
                    f"Knowledge Graph: {kg.get('title', 'No title')}"
                )
                formatted_results.append(
                    f"Description: {kg.get('description', 'No description')}"
                )

            return f"SerperAPI Google search results for '{query}':\n\n" + "\n".join(
                formatted_results
            )

    except Exception as e:
        return f"Error searching with SerperAPI: {str(e)}"


@tool(context=True)
def extract_webpage_tavily(url: str, tool_context: ToolContext) -> str:
    """
    Extract and summarize webpage content using Tavily's extract endpoint.

    Args:
        url: The URL of the webpage to extract and summarize
        tool_context: Tool context for accessing configuration

    Returns:
        Summarized webpage content
    """
    api_key = tool_context.invocation_state.get("tavily_api_key")
    if not api_key:
        return "Error: Tavily API key not configured. Please set TAVILY_API_KEY in your environment."

    try:
        # Tavily extract endpoint
        extract_url = "https://api.tavily.com/extract"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        payload = {"urls": [url]}

        with httpx.Client(timeout=30) as client:
            response = client.post(extract_url, json=payload, headers=headers)
            response.raise_for_status()

            data = response.json()

            if data.get("results"):
                result = data["results"][0]
                title = result.get("title", "No title")
                content = result.get("content", "No content")

                # Truncate content for readability
                if len(content) > 2000:
                    content = content[:2000] + "..."

                return f"""
Webpage Content from {url}:

Title: {title}

Content: {content}
"""
            else:
                return f"No content found for URL: {url}"

    except Exception as e:
        return f"Error extracting webpage with Tavily: {str(e)}"


@tool(context=True)
def comprehensive_web_search(query: str, tool_context: ToolContext) -> str:
    """
    Perform comprehensive web search using both Tavily and SerperAPI for maximum coverage.

    Args:
        query: The search query to research comprehensively
        tool_context: Tool context for accessing configuration

    Returns:
        Combined search results from multiple sources
    """
    try:
        # Search with both APIs
        tavily_results = search_tavily(query, tool_context)
        serper_results = search_serper(query, tool_context)

        combined_results = f"""
=== COMPREHENSIVE WEB SEARCH RESULTS FOR: {query} ===

=== TAVILY RESULTS ===
{tavily_results}

=== GOOGLE SEARCH RESULTS (SERPERAPI) ===
{serper_results}

=== END OF SEARCH RESULTS ===
"""
        return combined_results

    except Exception as e:
        return f"Error in comprehensive web search: {str(e)}"


@tool(context=True)
def get_github_repo_info(repo_url: str, tool_context: ToolContext) -> str:
    """
    Get information about a GitHub repository.

    Args:
        repo_url: The GitHub repository URL
        tool_context: Tool context for accessing configuration

    Returns:
        Repository information as formatted text
    """
    token = tool_context.invocation_state.get("github_token")
    if not token:
        return "Error: GitHub token not configured. Please set GITHUB_TOKEN in your environment."

    try:
        # Extract owner and repo from URL
        parts = repo_url.strip("/").split("/")
        if len(parts) < 2 or "github.com" not in parts:
            return "Invalid GitHub repository URL"

        owner = parts[-2]
        repo = parts[-1]

        # GitHub API endpoint
        api_url = f"https://api.github.com/repos/{owner}/{repo}"

        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
        }

        with httpx.Client(timeout=30) as client:
            response = client.get(api_url, headers=headers)
            response.raise_for_status()

            data = response.json()

            # Format repository information
            info = f"""
Repository: {data.get("full_name", "N/A")}
Description: {data.get("description", "N/A")}
Stars: {data.get("stargazers_count", 0)}
Forks: {data.get("forks_count", 0)}
Language: {data.get("language", "N/A")}
Created: {data.get("created_at", "N/A")}
Updated: {data.get("updated_at", "N/A")}
Clone URL: {data.get("clone_url", "N/A")}
README: {data.get("html_url", "N/A") + "#readme"}
"""
            return info.strip()

    except Exception as e:
        return f"Error getting GitHub repository info: {str(e)}"


@tool(context=True)
def search_medium_articles(query: str, tool_context: ToolContext) -> str:
    """
    Search for Medium articles on a specific topic.

    Args:
        query: The search query for Medium articles
        tool_context: Tool context for accessing configuration

    Returns:
        Medium article information as formatted text
    """
    try:
        # Use comprehensive search with site:medium.com filter
        search_query = f"{query} site:medium.com"
        search_results = comprehensive_web_search(search_query, tool_context)

        return f"Medium articles for '{query}':\n\n{search_results}"

    except Exception as e:
        return f"Error searching Medium articles: {str(e)}"
