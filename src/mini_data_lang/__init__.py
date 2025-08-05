"""
Mini Data Language - A simple DSL for data analysis and machine learning.

This package provides a domain-specific language for performing common data science tasks
including data loading, cleaning, visualization, and machine learning model training.
"""

__version__ = "1.0.0"
__author__ = "Ahmed Saadallah, Claude Sonnet 3.5 (Anthropic AI)"
__email__ = "ahmed.saadallah1997@gmail.com"

from .interpreter import DataLanguageInterpreter
from .exceptions import DataLanguageError, CommandNotFoundError, ValidationError

__all__ = [
    "DataLanguageInterpreter",
    "DataLanguageError", 
    "CommandNotFoundError",
    "ValidationError"
]
