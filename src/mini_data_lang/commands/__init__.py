"""
Command interface and base classes for the Mini Data Language.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import pandas as pd
from sklearn.base import BaseEstimator


class ExecutionContext:
    """Holds the execution state for the data language interpreter."""
    
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.df_test: Optional[pd.DataFrame] = None
        self.model: Optional[BaseEstimator] = None
        self.variables: Dict[str, Any] = {}
        self.plot_context: Dict[str, Any] = {}
    
    def reset(self):
        """Reset the execution context."""
        self.df = None
        self.df_test = None
        self.model = None
        self.variables.clear()
        self.plot_context.clear()


class Command(ABC):
    """Abstract base class for all commands."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        """Execute the command with given parameters."""
        pass
    
    @abstractmethod
    def validate_params(self, params: List[str]) -> bool:
        """Validate command parameters."""
        pass
    
    def get_help(self) -> str:
        """Get help text for this command."""
        return f"{self.name}: {self.description}"


class CommandRegistry:
    """Registry for all available commands."""
    
    def __init__(self):
        self._commands: Dict[str, Command] = {}
    
    def register(self, command: Command):
        """Register a new command."""
        self._commands[command.name] = command
    
    def get_command(self, name: str) -> Optional[Command]:
        """Get a command by name."""
        return self._commands.get(name)
    
    def list_commands(self) -> List[str]:
        """List all registered command names."""
        return list(self._commands.keys())
    
    def get_help(self, command_name: Optional[str] = None) -> str:
        """Get help for a specific command or all commands."""
        if command_name:
            command = self.get_command(command_name)
            return command.get_help() if command else f"Unknown command: {command_name}"
        
        help_text = "Available commands:\n"
        for command in self._commands.values():
            help_text += f"  {command.get_help()}\n"
        return help_text
