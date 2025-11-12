#!/usr/bin/env python3
"""Test script to verify the new CLI features work correctly."""

import os
import subprocess
import sys


def test_cli_help() -> bool:
    """Test that CLI help shows new options."""
    print("Testing CLI help...")

    result = subprocess.run(
        [sys.executable, "-m", "strands_blog_writer", "--help"],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        help_text = result.stdout

        # Check for new options
        assert "--words" in help_text, "Missing --words option"
        assert "--tone" in help_text, "Missing --tone option"
        assert "professional" in help_text, "Missing professional tone option"
        assert "conversational" in help_text, "Missing conversational tone option"
        assert "storytelling" in help_text, "Missing storytelling tone option"
        assert "opinionated" in help_text, "Missing opinionated tone option"

        print("✅ CLI help test passed!")
        return True
    else:
        print(f"❌ CLI help test failed: {result.stderr}")
        return False


def test_blog_graph_initialization() -> bool:
    """Test that BlogWriterGraph can be initialized with new parameters."""
    print("Testing BlogWriterGraph initialization...")

    try:
        # Set minimal environment variables to avoid errors
        os.environ["AWS_ACCESS_KEY_ID"] = "test_key"
        os.environ["AWS_SECRET_ACCESS_KEY"] = "test_secret"

        from strands_blog_writer.blog_graph import BlogWriterGraph

        # Test with new parameters
        graph = BlogWriterGraph(word_count=1500, tone="storytelling")

        # Check that parameters were stored
        assert graph.word_count == 1500, (
            f"Expected word_count=1500, got {graph.word_count}"
        )
        assert graph.tone == "storytelling", (
            f"Expected tone=storytelling, got {graph.tone}"
        )

        print("✅ BlogWriterGraph initialization test passed!")
        return True

    except Exception as e:
        print(f"❌ BlogWriterGraph initialization test failed: {e}")
        return False
    finally:
        # Clean up environment
        os.environ.pop("AWS_ACCESS_KEY_ID", None)
        os.environ.pop("AWS_SECRET_ACCESS_KEY", None)


def test_agent_initialization() -> bool:
    """Test that agents can be initialized with callback handlers."""
    print("Testing agent initialization...")

    try:
        os.environ["AWS_ACCESS_KEY_ID"] = "test_key"
        os.environ["AWS_SECRET_ACCESS_KEY"] = "test_secret"

        from strands_blog_writer.agents import (
            ContentEditorAgent,
            ContentPlannerAgent,
            ContentResearcherAgent,
            ContentWriterAgent,
        )

        # Test agent initialization without callback handler
        ContentPlannerAgent()
        ContentResearcherAgent()
        ContentWriterAgent()
        ContentEditorAgent()

        print("✅ Agent initialization test passed!")
        return True

    except Exception as e:
        print(f"❌ Agent initialization test failed: {e}")
        return False
    finally:
        os.environ.pop("AWS_ACCESS_KEY_ID", None)
        os.environ.pop("AWS_SECRET_ACCESS_KEY", None)


def test_tone_guidance() -> bool:
    """Test that tone guidance system works."""
    print("Testing tone guidance system...")

    try:
        from strands_blog_writer.blog_graph import BlogWriterGraph

        # Test each tone option
        tones = ["professional", "conversational", "storytelling", "opinionated"]

        for tone in tones:
            graph = BlogWriterGraph(tone=tone)
            guidance = graph._get_tone_guidance()

            assert guidance is not None, f"No guidance for tone: {tone}"
            assert len(guidance) > 0, f"Empty guidance for tone: {tone}"

            # Check that guidance contains relevant keywords
            if tone == "professional":
                assert any(
                    word in guidance.lower()
                    for word in ["expertise", "authoritative", "formal"]
                ), f"Professional guidance missing key terms: {guidance}"
            elif tone == "conversational":
                assert any(
                    word in guidance.lower()
                    for word in ["friendly", "relatable", "engaging"]
                ), f"Conversational guidance missing key terms: {guidance}"
            elif tone == "storytelling":
                assert any(
                    word in guidance.lower()
                    for word in ["narrative", "story", "compelling"]
                ), f"Storytelling guidance missing key terms: {guidance}"
            elif tone == "opinionated":
                assert any(
                    word in guidance.lower()
                    for word in ["opinion", "perspective", "bold"]
                ), f"Opinionated guidance missing key terms: {guidance}"

        print("✅ Tone guidance test passed!")
        return True

    except Exception as e:
        print(f"❌ Tone guidance test failed: {e}")
        return False


def main() -> int:
    """Run all tests."""
    print("🧪 Running integration tests for new features...\n")

    tests = [
        test_cli_help,
        test_blog_graph_initialization,
        test_agent_initialization,
        test_tone_guidance,
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1
        print()  # Add spacing between tests

    print("=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! New features are working correctly.")
        return 0
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
