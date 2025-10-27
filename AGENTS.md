# AGENTS.md for alignment_tracker

## Build/Lint/Test Commands
- Install dependencies: `pip install -r requirements.txt`
- Run all tests: `pytest`
- Run single test: `pytest path/to/test_file.py::test_function_name`
- Lint code: `flake8` or `black --check .`
- Format code: `black .`

## Architecture and Codebase Structure
- Main package: `alignment_tracker/` (core logic for tracking AI model alignment)
- Tests: `tests/` directory with pytest tests
- Data storage: Local SQLite database for alignment metrics
- APIs: Internal DSPy integration for model evaluation

## Code Style Guidelines
- Follow PEP8 with 88 char line length
- Use type hints for all functions
- Imports: Standard library first, then third-party, then local
- Naming: snake_case for variables/functions, CamelCase for classes
- Error handling: Use custom exceptions inheriting from ValueError
- Docstrings: Google style for all public functions
