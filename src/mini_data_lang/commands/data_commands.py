"""
Data loading and saving commands.
"""

import re
from typing import List
import pandas as pd

from . import Command, ExecutionContext
from ..exceptions import ValidationError, FileOperationError, DataNotLoadedError
from ..utils import parse_quoted_string


class LoadCommand(Command):
    """Load data from a CSV file."""
    
    def __init__(self):
        super().__init__("load", "Load data from a CSV file")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if not self.validate_params(params):
            raise ValidationError("load", "Expected filename", line_number)
        
        filename = parse_quoted_string(" ".join(params))
        if not filename:
            raise ValidationError("load", "Filename must be quoted", line_number)
        
        try:
            context.df = pd.read_csv(filename)
            print(f"Loaded {filename} ({len(context.df)} rows, {len(context.df.columns)} columns)")
        except FileNotFoundError:
            raise FileOperationError("load", filename, "File not found", line_number)
        except pd.errors.EmptyDataError:
            raise FileOperationError("load", filename, "File is empty", line_number)
        except Exception as e:
            raise FileOperationError("load", filename, str(e), line_number)


class SaveCommand(Command):
    """Save data to a CSV file."""
    
    def __init__(self):
        super().__init__("save", "Save data to a CSV file")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("save", "Expected filename", line_number)
        
        filename = parse_quoted_string(" ".join(params))
        if not filename:
            raise ValidationError("save", "Filename must be quoted", line_number)
        
        try:
            context.df.to_csv(filename, index=False)
            print(f"Saved to {filename} ({len(context.df)} rows)")
        except Exception as e:
            raise FileOperationError("save", filename, str(e), line_number)


class ShowHeadCommand(Command):
    """Show the first n rows of the dataset."""
    
    def __init__(self):
        super().__init__("show_head", "Show the first n rows (default 5)")
    
    def validate_params(self, params: List[str]) -> bool:
        return True  # n is optional
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        n = 5  # default
        if params:
            try:
                n = int(params[0])
            except ValueError:
                raise ValidationError("show_head", "Number of rows must be an integer", line_number)
        
        print(context.df.head(n))


class ShowColumnsCommand(Command):
    """Show all column names."""
    
    def __init__(self):
        super().__init__("show_columns", "Show all column names")
    
    def validate_params(self, params: List[str]) -> bool:
        return True
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        print(context.df.columns.tolist())


class ShowStatsCommand(Command):
    """Show summary statistics."""
    
    def __init__(self):
        super().__init__("show_stats", "Show summary statistics")
    
    def validate_params(self, params: List[str]) -> bool:
        return True
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        print(context.df.describe())


class InfoCommand(Command):
    """Show dataset information."""
    
    def __init__(self):
        super().__init__("info", "Show dataset information")
    
    def validate_params(self, params: List[str]) -> bool:
        return True
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        print(context.df.info())
