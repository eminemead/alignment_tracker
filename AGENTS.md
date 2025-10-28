# AGENTS.md for alignment_tracker

## Build/Lint/Test Commands
- Install dependencies: `pip install -r requirements.txt`
- Run all tests: `pytest`
- Run single test: `pytest path/to/test_file.py::test_function_name`
- Lint code: `flake8` or `black --check .`
- Format code: `black .`

## Configuration Setup
- Copy `.env.example` to `.env` and fill in your credentials
- Required API keys: `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, or `OPENAI_API_KEY`
- Database: StarRocks connection parameters in `.env`

## Architecture and Codebase Structure
- Main package: `alignment_tracker/` (core logic for tracking AI model alignment)
- Tests: `tests/` directory with pytest tests
- Data storage: StarRocks database for meeting data, local CSV for filtered results
- APIs: DSPy integration with Anthropic/OpenRouter/OpenAI for LLM analysis

## Code Style Guidelines
- Follow PEP8 with 88 char line length
- Use type hints for all functions
- Imports: Standard library first, then third-party, then local
- Naming: snake_case for variables/functions, CamelCase for classes
- Error handling: Use custom exceptions inheriting from ValueError
- Docstrings: Google style for all public functions
