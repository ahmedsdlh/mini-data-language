"""
Utility functions for the Mini Data Language.
"""

import re
from typing import List, Optional, Dict, Any


def parse_quoted_string(text: str) -> Optional[str]:
    """Parse a quoted string from text."""
    matches = re.findall(r'"(.*?)"', text)
    return matches[0] if matches else None


def parse_key_value_params(text: str) -> Dict[str, str]:
    """Parse key=value parameters from text."""
    params = {}
    for param in text.split():
        if "=" in param:
            key, value = param.split("=", 1)
            params[key.strip()] = value.strip()
    return params


def split_command_line(line: str) -> tuple[str, List[str]]:
    """Split a command line into command and parameters."""
    parts = line.strip().split()
    if not parts:
        return "", []
    return parts[0], parts[1:]


def parse_column_list(text: str) -> List[str]:
    """Parse a comma-separated list of column names."""
    return [col.strip() for col in text.split(",") if col.strip()]


def safe_eval(expression: str, allowed_vars: Dict[str, Any]) -> Any:
    """Safely evaluate an expression with limited scope."""
    # This is a simplified version - in production, you'd want more robust sandboxing
    allowed_names = {
        "__builtins__": {},
        **allowed_vars
    }
    return eval(expression, allowed_names)


def format_error_message(error: Exception, line_number: Optional[int] = None) -> str:
    """Format an error message with optional line number."""
    if line_number is not None:
        return f"Line {line_number}: {str(error)}"
    return str(error)


def validate_column_exists(df, column_name: str, line_number: Optional[int] = None) -> None:
    """Validate that a column exists in the dataframe."""
    if column_name not in df.columns:
        from .exceptions import ValidationError
        raise ValidationError(
            "column_validation", 
            f"Column '{column_name}' not found. Available columns: {list(df.columns)}", 
            line_number
        )


def normalize_command_name(command: str) -> str:
    """Normalize command name to lowercase with underscores."""
    return command.lower().replace("-", "_")
