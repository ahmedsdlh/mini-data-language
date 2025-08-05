"""
Data transformation commands.
"""

import re
from typing import List
import pandas as pd

from . import Command, ExecutionContext
from ..exceptions import ValidationError, DataNotLoadedError
from ..utils import parse_quoted_string, parse_column_list, safe_eval, validate_column_exists


class FilterCommand(Command):
    """Filter rows based on a condition."""
    
    def __init__(self):
        super().__init__("filter", "Filter rows based on a condition")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("filter", "Expected condition", line_number)
        
        condition = " ".join(params)
        try:
            context.df = context.df.query(condition)
            print(f"Filtered: {condition} ({len(context.df)} rows remaining)")
        except Exception as e:
            raise ValidationError("filter", f"Invalid condition: {str(e)}", line_number)


class SelectCommand(Command):
    """Select specific columns."""
    
    def __init__(self):
        super().__init__("select", "Select specific columns")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("select", "Expected column names", line_number)
        
        columns = parse_column_list(" ".join(params))
        
        # Validate columns exist
        for col in columns:
            validate_column_exists(context.df, col, line_number)
        
        try:
            context.df = context.df[columns]
            print(f"Selected columns: {columns}")
        except Exception as e:
            raise ValidationError("select", str(e), line_number)


class DropCommand(Command):
    """Drop specific columns."""
    
    def __init__(self):
        super().__init__("drop", "Drop specific columns")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("drop", "Expected column names", line_number)
        
        columns = parse_column_list(" ".join(params))
        
        # Validate columns exist
        for col in columns:
            validate_column_exists(context.df, col, line_number)
        
        try:
            context.df = context.df.drop(columns=columns)
            print(f"Dropped columns: {columns}")
        except Exception as e:
            raise ValidationError("drop", str(e), line_number)


class DropNaCommand(Command):
    """Drop rows with missing values."""
    
    def __init__(self):
        super().__init__("dropna", "Drop rows with missing values")
    
    def validate_params(self, params: List[str]) -> bool:
        return True
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        original_count = len(context.df)
        context.df = context.df.dropna()
        dropped_count = original_count - len(context.df)
        print(f"Dropped {dropped_count} rows with missing values ({len(context.df)} rows remaining)")


class FillNaCommand(Command):
    """Fill missing values with a specified value."""
    
    def __init__(self):
        super().__init__("fillna", "Fill missing values with a specified value")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("fillna", "Expected fill value", line_number)
        
        value = " ".join(params)
        try:
            # Try to convert to float if possible
            try:
                value = float(value)
            except ValueError:
                pass  # Keep as string
            
            context.df = context.df.fillna(value)
            print(f"Filled missing values with: {value}")
        except Exception as e:
            raise ValidationError("fillna", str(e), line_number)


class ReplaceCommand(Command):
    """Replace values in the dataset."""
    
    def __init__(self):
        super().__init__("replace", "Replace values in the dataset")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        line_text = " ".join(params)
        quoted_strings = re.findall(r'"(.*?)"', line_text)
        
        if len(quoted_strings) != 2:
            raise ValidationError("replace", "Expected two quoted strings: old_value and new_value", line_number)
        
        old_value, new_value = quoted_strings
        try:
            context.df.replace(old_value, new_value, inplace=True)
            print(f"Replaced '{old_value}' with '{new_value}'")
        except Exception as e:
            raise ValidationError("replace", str(e), line_number)


class NewColCommand(Command):
    """Create a new column from an expression."""
    
    def __init__(self):
        super().__init__("newcol", "Create a new column from an expression")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        line_text = " ".join(params)
        match = re.match(r'"(.*?)"\s*=\s*(.*)', line_text)
        
        if not match:
            raise ValidationError("newcol", 'Expected format: "column_name" = expression', line_number)
        
        column_name, expression = match.groups()
        
        try:
            context.df[column_name] = context.df.eval(expression)
            print(f"Created column '{column_name}' with expression: {expression}")
        except Exception as e:
            raise ValidationError("newcol", f"Invalid expression: {str(e)}", line_number)


class ApplyCommand(Command):
    """Apply a function to a column."""
    
    def __init__(self):
        super().__init__("apply", "Apply a function to a column")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        line_text = " ".join(params)
        match = re.match(r'"(.*?)"\s+(.+)', line_text)
        
        if not match:
            raise ValidationError("apply", 'Expected format: "column_name" lambda_function', line_number)
        
        column_name, func_code = match.groups()
        
        validate_column_exists(context.df, column_name, line_number)
        
        if not func_code.startswith("lambda"):
            raise ValidationError("apply", "Function must be a lambda expression", line_number)
        
        try:
            func = eval(func_code)
            context.df[column_name] = context.df[column_name].apply(func)
            print(f"Applied function to column '{column_name}'")
        except Exception as e:
            raise ValidationError("apply", f"Invalid lambda function: {str(e)}", line_number)


class SortCommand(Command):
    """Sort the dataset by a column."""
    
    def __init__(self):
        super().__init__("sort", "Sort the dataset by a column")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("sort", "Expected column name", line_number)
        
        column = params[0]
        ascending = True
        
        if len(params) > 1 and params[1].lower() == "desc":
            ascending = False
        
        validate_column_exists(context.df, column, line_number)
        
        try:
            context.df = context.df.sort_values(by=column, ascending=ascending)
            direction = "ascending" if ascending else "descending"
            print(f"Sorted by '{column}' ({direction})")
        except Exception as e:
            raise ValidationError("sort", str(e), line_number)


class GroupByCommand(Command):
    """Group by a column and apply an aggregation function."""
    
    def __init__(self):
        super().__init__("groupby", "Group by a column and apply an aggregation function")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 3
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("groupby", "Expected: group_column agg_function agg_column", line_number)
        
        group_col, agg_func, agg_col = params[0], params[1], params[2]
        
        validate_column_exists(context.df, group_col, line_number)
        validate_column_exists(context.df, agg_col, line_number)
        
        try:
            if agg_func == "count":
                result = context.df.groupby(group_col)[agg_col].count()
            elif agg_func == "mean":
                result = context.df.groupby(group_col)[agg_col].mean()
            elif agg_func == "sum":
                result = context.df.groupby(group_col)[agg_col].sum()
            elif agg_func == "min":
                result = context.df.groupby(group_col)[agg_col].min()
            elif agg_func == "max":
                result = context.df.groupby(group_col)[agg_col].max()
            else:
                raise ValidationError("groupby", "Supported functions: count, mean, sum, min, max", line_number)
            
            print(f"Group by {group_col}, {agg_func} of {agg_col}:")
            print(result)
        except Exception as e:
            raise ValidationError("groupby", str(e), line_number)
