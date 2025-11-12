# Agent Instructions for strands-blog-writer-agent

## Environment Setup
- Use `uv` for Python package management and virtual environments
- Activate the virtual environment in `.venv` (repo root)

## Development Commands
- Install dependencies: `uv pip install -e .`
- Run tests: `uv run pytest`
- Run single test: `uv run pytest path/to/test.py::test_function`
- Lint code: `uv run ruff check .`
- Format code: `uv run ruff format .`
- Type check: `uv run mypy .`

## Code Style Guidelines
- Use `ruff` for formatting and linting
- Follow PEP 8 for Python code style
- Use type hints for all function parameters and return values
- Import organization: standard library → third-party → local imports
- Use f-strings for string formatting
- Handle errors with explicit exception handling
- Use descriptive variable and function names (snake_case)
- Keep functions focused and small