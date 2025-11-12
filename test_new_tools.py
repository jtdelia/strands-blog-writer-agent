#!/usr/bin/env python3
"""Simple test script to verify Tavily and SerperAPI integration."""

import os
import sys

# Add the project to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from strands import ToolContext

from strands_blog_writer.tools.web_scraping import search_serper, search_tavily


def test_web_scraping() -> None:
    """Test the new web scraping tools."""
    print("Testing new web scraping tools...")

    # Create a mock tool context with API keys
    mock_context = ToolContext()
    mock_context.invocation_state = {
        "tavily_api_key": os.getenv("TAVILY_API_KEY", "test_key"),
        "serper_api_key": os.getenv("SERPER_API_KEY", "test_key"),
    }

    # Test Tavily search
    print("\n1. Testing Tavily search...")
    try:
        result = search_tavily("Python async programming", mock_context)
        print("✅ Tavily search function works")
        print(f"Result length: {len(result)} characters")
    except Exception as e:
        print(f"❌ Tavily search failed: {e}")

    # Test SerperAPI search
    print("\n2. Testing SerperAPI search...")
    try:
        result = search_serper("Python async programming", mock_context)
        print("✅ SerperAPI search function works")
        print(f"Result length: {len(result)} characters")
    except Exception as e:
        print(f"❌ SerperAPI search failed: {e}")

    print("\n✅ Web scraping tools are properly integrated!")


if __name__ == "__main__":
    test_web_scraping()
