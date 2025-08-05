"""
Main interpreter for the Mini Data Language.
"""

import logging
import re
from typing import List, Optional, TextIO
from pathlib import Path

from .commands import Command, CommandRegistry, ExecutionContext
from .commands.data_commands import (
    LoadCommand, SaveCommand, ShowHeadCommand, ShowColumnsCommand, 
    ShowStatsCommand, InfoCommand
)
from .commands.transform_commands import (
    FilterCommand, SelectCommand, DropCommand, DropNaCommand, FillNaCommand,
    ReplaceCommand, NewColCommand, ApplyCommand, SortCommand, GroupByCommand
)
from .commands.viz_commands import (
    HistogramCommand, ScatterCommand, BarCommand, BoxplotCommand, ExportPlotCommand
)
from .commands.ml_commands import (
    SplitCommand, ModelCommand, PredictCommand, EvaluateCommand
)
from .exceptions import DataLanguageError, CommandNotFoundError
from .utils import split_command_line, normalize_command_name


class DataLanguageInterpreter:
    """Main interpreter for the Mini Data Language."""
    
    def __init__(self, debug: bool = False):
        self.context = ExecutionContext()
        self.registry = CommandRegistry()
        self.debug = debug
        
        # Set up logging
        logging.basicConfig(
            level=logging.DEBUG if debug else logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        self._register_commands()
    
    def _register_commands(self):
        """Register all available commands."""
        commands = [
            # Data commands
            LoadCommand(),
            SaveCommand(),
            ShowHeadCommand(),
            ShowColumnsCommand(),
            ShowStatsCommand(),
            InfoCommand(),
            
            # Transform commands
            FilterCommand(),
            SelectCommand(),
            DropCommand(),
            DropNaCommand(),
            FillNaCommand(),
            ReplaceCommand(),
            NewColCommand(),
            ApplyCommand(),
            SortCommand(),
            GroupByCommand(),
            
            # Visualization commands
            HistogramCommand(),
            ScatterCommand(),
            BarCommand(),
            BoxplotCommand(),
            ExportPlotCommand(),
            
            # ML commands
            SplitCommand(),
            ModelCommand(),
            PredictCommand(),
            EvaluateCommand(),
        ]
        
        for command in commands:
            self.registry.register(command)
        
        self.logger.info(f"Registered {len(commands)} commands")
    
    def execute_script(self, script_path: str) -> None:
        """Execute a script file."""
        script_file = Path(script_path)
        
        if not script_file.exists():
            raise FileNotFoundError(f"Script file not found: {script_path}")
        
        self.logger.info(f"Executing script: {script_path}")
        
        try:
            with open(script_file, 'r', encoding='utf-8') as f:
                self.execute_lines(f, script_path)
        except Exception as e:
            self.logger.error(f"Error executing script {script_path}: {e}")
            raise
    
    def execute_lines(self, lines: TextIO, source_name: str = "<input>") -> None:
        """Execute lines from a file or input stream."""
        line_number = 0
        
        try:
            for line in lines:
                line_number += 1
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                if self.debug:
                    self.logger.debug(f"Executing line {line_number}: {line}")
                
                try:
                    self.execute_line(line, line_number)
                except DataLanguageError as e:
                    self.logger.error(f"Error in {source_name}:{line_number}: {e}")
                    print(f"Error: {e}")
                    continue
                except Exception as e:
                    self.logger.error(f"Unexpected error in {source_name}:{line_number}: {e}")
                    print(f"Unexpected error: {e}")
                    if self.debug:
                        raise
                    continue
                    
        except Exception as e:
            self.logger.error(f"Fatal error executing {source_name}: {e}")
            raise
    
    def execute_line(self, line: str, line_number: Optional[int] = None) -> None:
        """Execute a single line of code."""
        # Handle conditional statements
        if line.startswith('if '):
            self._execute_conditional(line, line_number)
            return
        
        # Parse command and parameters
        command_name, params = split_command_line(line)
        
        if not command_name:
            return
        
        # Normalize command name
        command_name = normalize_command_name(command_name)
        
        # Get command from registry
        command = self.registry.get_command(command_name)
        
        if command is None:
            raise CommandNotFoundError(command_name, line_number)
        
        # Execute command
        try:
            command.execute(params, self.context, line_number or 0)
        except Exception as e:
            if isinstance(e, DataLanguageError):
                raise
            raise DataLanguageError(f"Error executing '{command_name}': {str(e)}", line_number)
    
    def _execute_conditional(self, line: str, line_number: Optional[int] = None) -> None:
        """Execute a conditional statement (if...end block)."""
        # This is a simplified implementation
        # In a full implementation, you'd want proper parsing and block handling
        match = re.match(r'if (.+)', line)
        if not match:
            raise DataLanguageError("Invalid if statement syntax", line_number)
        
        condition = match.group(1)
        
        # For now, we'll just print that conditionals are not fully implemented
        print(f"Conditional execution not fully implemented: {condition}")
        print("This feature will be available in a future version.")
    
    def interactive_mode(self) -> None:
        """Start interactive mode."""
        print("Mini Data Language Interactive Mode")
        print("Type 'help' for available commands, 'exit' to quit")
        print()
        
        while True:
            try:
                line = input("mdl> ").strip()
                
                if not line:
                    continue
                
                if line.lower() in ['exit', 'quit']:
                    print("Goodbye!")
                    break
                
                if line.lower() == 'help':
                    print(self.registry.get_help())
                    continue
                
                if line.lower().startswith('help '):
                    command_name = line[5:].strip()
                    print(self.registry.get_help(command_name))
                    continue
                
                self.execute_line(line)
                
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit")
                continue
            except EOFError:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}")
                continue
    
    def reset(self) -> None:
        """Reset the interpreter state."""
        self.context.reset()
        self.logger.info("Interpreter state reset")
    
    def get_context_info(self) -> dict:
        """Get information about the current execution context."""
        info = {
            'data_loaded': self.context.df is not None,
            'test_data_available': self.context.df_test is not None,
            'model_trained': self.context.model is not None,
            'variables': len(self.context.variables),
        }
        
        if self.context.df is not None:
            info.update({
                'data_shape': self.context.df.shape,
                'data_columns': list(self.context.df.columns),
            })
        
        if self.context.model is not None:
            info.update({
                'model_type': getattr(self.context.model, 'model_type_', 'unknown'),
                'model_features': getattr(self.context.model, 'feature_names_in_', []),
                'model_target': getattr(self.context.model, 'target_name_', 'unknown'),
            })
        
        return info
