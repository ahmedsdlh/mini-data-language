"""
Custom exceptions for the Mini Data Language.
"""

from typing import Optional


class DataLanguageError(Exception):
    """Base exception for all Mini Data Language errors."""
    
    def __init__(self, message: str, line_number: Optional[int] = None):
        self.message = message
        self.line_number = line_number
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        if self.line_number is not None:
            return f"Line {self.line_number}: {self.message}"
        return self.message


class CommandNotFoundError(DataLanguageError):
    """Raised when an unknown command is encountered."""
    
    def __init__(self, command: str, line_number: Optional[int] = None):
        message = f"Unknown command: '{command}'"
        super().__init__(message, line_number)


class ValidationError(DataLanguageError):
    """Raised when command parameters are invalid."""
    
    def __init__(self, command: str, message: str, line_number: Optional[int] = None):
        formatted_message = f"Invalid parameters for '{command}': {message}"
        super().__init__(formatted_message, line_number)


class DataNotLoadedError(DataLanguageError):
    """Raised when trying to operate on data that hasn't been loaded."""
    
    def __init__(self, line_number: Optional[int] = None):
        message = "No data loaded. Use 'load' command first."
        super().__init__(message, line_number)


class ModelNotTrainedError(DataLanguageError):
    """Raised when trying to use a model that hasn't been trained."""
    
    def __init__(self, line_number: Optional[int] = None):
        message = "No model trained. Use 'model' command first."
        super().__init__(message, line_number)


class FileOperationError(DataLanguageError):
    """Raised when file operations fail."""
    
    def __init__(self, operation: str, filename: str, reason: str, line_number: Optional[int] = None):
        message = f"Failed to {operation} file '{filename}': {reason}"
        super().__init__(message, line_number)
