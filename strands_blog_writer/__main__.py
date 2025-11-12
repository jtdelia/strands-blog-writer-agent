"""Strands Blog Writer Agent - Main entry point."""

import asyncio
import sys

from .main import main as async_main


def main() -> None:
    """Synchronous entry point that runs the async main function."""
    exit_code = asyncio.run(async_main())
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
