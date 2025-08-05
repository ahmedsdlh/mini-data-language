# Development Guide

## Setting Up Development Environment

1. Clone the repository:
```bash
git clone https://github.com/ahmed-saadallah/mini-data-lang.git
cd mini-data-lang
```

2. Create a virtual environment:
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. Install in development mode:
```bash
pip install -e ".[dev]"
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=mini_data_lang --cov-report=html

# Run specific test
pytest tests/test_data_commands.py::TestLoadCommand::test_load_valid_file
```

## Code Quality

```bash
# Format code
black src tests

# Sort imports
isort src tests

# Type checking
mypy src

# Linting
flake8 src
```

## Adding New Commands

1. Create a new command class in the appropriate module under `src/mini_data_lang/commands/`
2. Inherit from the `Command` base class
3. Implement required methods:
   - `__init__()`: Set command name and description
   - `validate_params()`: Validate input parameters
   - `execute()`: Implement command logic
4. Register the command in `interpreter.py`
5. Add comprehensive tests in the `tests/` directory

## Project Structure

```
mini-data-lang/
├── src/mini_data_lang/          # Main package
│   ├── commands/                # Command implementations
│   ├── __init__.py             # Package exports
│   ├── cli.py                  # Command-line interface
│   ├── interpreter.py          # Main interpreter
│   ├── exceptions.py           # Custom exceptions
│   └── utils.py                # Utility functions
├── tests/                      # Test suite
├── examples/                   # Example scripts
├── docs/                       # Documentation
├── requirements.txt            # Dependencies
├── pyproject.toml             # Build configuration
└── README.md                  # Project documentation
```

## Release Process

1. Update version in `src/mini_data_lang/__init__.py`
2. Update `CHANGELOG.md`
3. Run full test suite
4. Create git tag
5. Build and upload to PyPI
