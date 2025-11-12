"""Main orchestrator script for the blog writer agent system."""

import argparse
import asyncio
import json
import os
from typing import Any

from strands_blog_writer.blog_graph import BlogWriterGraph
from strands_blog_writer.config import settings


def setup_environment() -> bool:
    """Ensure environment variables are set."""
    required_vars = [
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
    ]

    missing_vars = [
        var for var in required_vars if not getattr(settings, var.lower(), None)
    ]

    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these in your .env file or environment.")
        return False

    # Optional variables
    optional_vars = {
        "TAVILY_API_KEY": settings.tavily_api_key,
        "SERPER_API_KEY": settings.serper_api_key,
        "GITHUB_TOKEN": settings.github_token,
    }

    print("✅ Environment configuration:")
    print(f"   - AWS Region: {settings.aws_region}")
    print(f"   - Default Model: {settings.default_model_id}")

    for var, value in optional_vars.items():
        status = "✅" if value else "⚠️"
        print(f"   - {var}: {status} {'Set' if value else 'Not set (optional)'}")

    return True


def print_result_summary(result: dict[str, Any]) -> None:
    """Print a summary of the blog creation result."""
    print("\n" + "=" * 60)
    print("📝 BLOG CREATION SUMMARY")
    print("=" * 60)

    print(f"Status: {result['status']}")
    print(f"Topic: {result['topic']}")
    print(f"Target Audience: {result['target_audience']}")
    print(f"Execution Time: {result['execution_time']}ms")

    print(f"\n🔄 Execution Order: {' → '.join(result['execution_order'])}")

    metrics = result.get("metrics", {})
    print("\n📊 Metrics:")
    print(f"   - Total Nodes: {metrics.get('total_nodes', 'N/A')}")
    print(f"   - Completed Nodes: {metrics.get('completed_nodes', 'N/A')}")
    print(f"   - Failed Nodes: {metrics.get('failed_nodes', 'N/A')}")

    usage = metrics.get("accumulated_usage", {})
    if usage:
        print(f"   - Input Tokens: {usage.get('inputTokens', 'N/A')}")
        print(f"   - Output Tokens: {usage.get('outputTokens', 'N/A')}")

    # Show content previews
    if result.get("outline"):
        print("\n📋 Outline Preview:")
        outline = (
            result["outline"][:200] + "..."
            if len(result["outline"]) > 200
            else result["outline"]
        )
        print(f"   {outline}")

    if result.get("edited_blog_post"):
        print("\n📄 Final Blog Post Preview:")
        post = (
            result["edited_blog_post"][:300] + "..."
            if len(result["edited_blog_post"]) > 300
            else result["edited_blog_post"]
        )
        print(f"   {post}")


def extract_content_from_node_result(node_result_str: str) -> str:
    """Extract the actual text content from a NodeResult string."""
    try:
        # The NodeResult contains: message={'role': 'assistant', 'content': [{'text': '...'}]}
        # We need to extract the 'text' value from inside the content list

        # Find the start of the text content
        text_marker = "'text': '"
        start_idx = node_result_str.find(text_marker)

        if start_idx == -1:
            # Try alternate format with double quotes
            text_marker = '"text": "'
            start_idx = node_result_str.find(text_marker)

        if start_idx == -1:
            return node_result_str

        # Move past the marker
        start_idx += len(text_marker)

        # Find the end - need to handle escaped quotes
        # We're looking for a quote that's followed by }]} (end of content array)
        end_idx = start_idx
        depth = 0

        while end_idx < len(node_result_str):
            char = node_result_str[end_idx]

            # Check if we found an unescaped quote
            if char == "'" or char == '"':
                # Count preceding backslashes
                num_backslashes = 0
                check_idx = end_idx - 1
                while check_idx >= 0 and node_result_str[check_idx] == "\\":
                    num_backslashes += 1
                    check_idx -= 1

                # If even number of backslashes (including 0), the quote is not escaped
                if num_backslashes % 2 == 0:
                    # Check if this is followed by }]} pattern (end of content)
                    remaining = node_result_str[end_idx : end_idx + 10]
                    if remaining.startswith("'}]}") or remaining.startswith('"}]}'):
                        break

            end_idx += 1

        if end_idx >= len(node_result_str):
            end_idx = len(node_result_str)

        # Extract and clean the content
        content = node_result_str[start_idx:end_idx]

        # Unescape special characters
        content = content.replace("\\n", "\n")
        content = content.replace("\\'", "'")
        content = content.replace('\\"', '"')
        content = content.replace("\\\\", "\\")

        return content

    except Exception as e:
        print(f"⚠️ Error extracting content: {e}")
        return node_result_str


def save_result(result: dict[str, Any], topic: str) -> None:
    """Save the result to a file."""
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)

    # Generate filename from topic
    safe_topic = "".join(
        c for c in topic if c.isalnum() or c in (" ", "-", "_")
    ).rstrip()
    filename = f"output/{safe_topic.replace(' ', '_')}_blog_post.json"

    # Save result
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    # Save blog post as markdown
    md_filename = None
    # Use the blog_post field (actual content) rather than edited_blog_post (editor notes)
    blog_content = result.get("blog_post") or result.get("edited_blog_post")
    if blog_content:
        md_filename = f"output/{safe_topic.replace(' ', '_')}_blog_post.md"
        with open(md_filename, "w", encoding="utf-8") as f:
            # Don't add a duplicate title - the blog content already has one
            content = extract_content_from_node_result(blog_content)
            f.write(content)

    print("\n💾 Results saved to:")
    print(f"   - JSON: {filename}")
    print(f"   - Markdown: {md_filename}")


async def main() -> int:
    """Main entry point for the blog writer system."""
    parser = argparse.ArgumentParser(
        description="Create technical blog posts using AI agents"
    )
    parser.add_argument("topic", help="The topic for the blog post")
    parser.add_argument(
        "--audience",
        default="technical professionals",
        help="Target audience for the blog post",
    )
    parser.add_argument("--model", help="Bedrock model ID to use (overrides default)")
    parser.add_argument(
        "--async-mode", action="store_true", help="Run in asynchronous mode"
    )
    parser.add_argument("--save", action="store_true", help="Save results to files")
    parser.add_argument(
        "--stream", action="store_true", help="Stream execution events in real-time"
    )
    parser.add_argument(
        "--words",
        type=int,
        default=1000,
        help="Desired length of blog post in words (default: 1000)",
    )
    parser.add_argument(
        "--tone",
        choices=["professional", "conversational", "storytelling", "opinionated"],
        default="professional",
        help="Tone of the blog post (default: professional)",
    )
    parser.add_argument(
        "--url-sources",
        nargs="*",
        help="List of URLs to use as research sources",
    )

    args = parser.parse_args()

    # Setup and validate environment
    if not setup_environment():
        return 1

    print(f"\n🚀 Starting blog creation for: '{args.topic}'")
    print(f"🎯 Target Audience: {args.audience}")
    print(f"📏 Target Length: {args.words} words")
    print(f"🎭 Tone: {args.tone}")
    if args.url_sources:
        print(f"🔗 URL Sources: {len(args.url_sources)} provided")

    try:
        # Create blog writer graph
        blog_graph = BlogWriterGraph(model_id=args.model, url_sources=args.url_sources)

        # Prepare invocation state with API keys
        invocation_state = {
            "aws_region": settings.aws_region,
            "tavily_api_key": settings.tavily_api_key,
            "serper_api_key": settings.serper_api_key,
            "github_token": settings.github_token,
            "url_sources": args.url_sources or [],
        }

        # Execute blog creation
        if args.async_mode:
            print("⚡ Running in asynchronous mode...")
            result = await blog_graph.create_blog_post_async(
                topic=args.topic,
                target_audience=args.audience,
                word_count=args.words,
                tone=args.tone,
                invocation_state=invocation_state,
            )
        else:
            print("🔄 Running in synchronous mode...")
            result = blog_graph.create_blog_post(
                topic=args.topic,
                target_audience=args.audience,
                word_count=args.words,
                tone=args.tone,
                invocation_state=invocation_state,
            )

        # Print results
        print_result_summary(result)

        # Save if requested
        if args.save:
            save_result(result, args.topic)

        # Return appropriate exit code
        status = result["status"]
        # Handle both string and enum status formats
        if hasattr(status, "value"):
            # It's an enum, get the value
            status = status.value
        # Status is stringified as "Status.COMPLETED" in blog_graph.py
        return 0 if "COMPLETED" in status else 1

    except KeyboardInterrupt:
        print("\n❌ Blog creation interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error during blog creation: {str(e)}")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
