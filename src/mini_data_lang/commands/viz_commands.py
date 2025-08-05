"""
Data visualization commands.
"""

from typing import List
import matplotlib.pyplot as plt

from . import Command, ExecutionContext
from ..exceptions import ValidationError, DataNotLoadedError
from ..utils import parse_quoted_string, validate_column_exists


class HistogramCommand(Command):
    """Create a histogram of a column."""
    
    def __init__(self):
        super().__init__("histogram", "Create a histogram of a column")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("histogram", "Expected column name", line_number)
        
        column = params[0]
        validate_column_exists(context.df, column, line_number)
        
        try:
            plt.figure(figsize=(10, 6))
            context.df[column].hist(bins=30)
            plt.xlabel(column)
            plt.ylabel('Frequency')
            plt.title(f"Histogram of {column}")
            plt.grid(True, alpha=0.3)
            plt.show()
            
            # Store plot context for potential export
            context.plot_context = {
                'type': 'histogram',
                'column': column,
                'title': f"Histogram of {column}"
            }
            
        except Exception as e:
            raise ValidationError("histogram", str(e), line_number)


class ScatterCommand(Command):
    """Create a scatter plot of two columns."""
    
    def __init__(self):
        super().__init__("scatter", "Create a scatter plot of two columns")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 2
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("scatter", "Expected two column names", line_number)
        
        x_col, y_col = params[0], params[1]
        validate_column_exists(context.df, x_col, line_number)
        validate_column_exists(context.df, y_col, line_number)
        
        try:
            plt.figure(figsize=(10, 6))
            plt.scatter(context.df[x_col], context.df[y_col], alpha=0.6)
            plt.xlabel(x_col)
            plt.ylabel(y_col)
            plt.title(f"Scatter Plot: {x_col} vs {y_col}")
            plt.grid(True, alpha=0.3)
            plt.show()
            
            context.plot_context = {
                'type': 'scatter',
                'x_column': x_col,
                'y_column': y_col,
                'title': f"Scatter Plot: {x_col} vs {y_col}"
            }
            
        except Exception as e:
            raise ValidationError("scatter", str(e), line_number)


class BarCommand(Command):
    """Create a bar plot."""
    
    def __init__(self):
        super().__init__("bar", "Create a bar plot")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 2
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("bar", "Expected group column and value column", line_number)
        
        group_col, value_col = params[0], params[1]
        validate_column_exists(context.df, group_col, line_number)
        validate_column_exists(context.df, value_col, line_number)
        
        try:
            plt.figure(figsize=(10, 6))
            grouped_data = context.df.groupby(group_col)[value_col].mean()
            grouped_data.plot(kind="bar")
            plt.xlabel(group_col)
            plt.ylabel(f"Mean {value_col}")
            plt.title(f"Bar Plot: Mean {value_col} by {group_col}")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()
            
            context.plot_context = {
                'type': 'bar',
                'group_column': group_col,
                'value_column': value_col,
                'title': f"Bar Plot: Mean {value_col} by {group_col}"
            }
            
        except Exception as e:
            raise ValidationError("bar", str(e), line_number)


class BoxplotCommand(Command):
    """Create a boxplot of a column."""
    
    def __init__(self):
        super().__init__("boxplot", "Create a boxplot of a column")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("boxplot", "Expected column name", line_number)
        
        column = params[0]
        validate_column_exists(context.df, column, line_number)
        
        try:
            plt.figure(figsize=(8, 6))
            context.df.boxplot(column=column)
            plt.title(f"Boxplot of {column}")
            plt.ylabel(column)
            plt.grid(True, alpha=0.3)
            plt.show()
            
            context.plot_context = {
                'type': 'boxplot',
                'column': column,
                'title': f"Boxplot of {column}"
            }
            
        except Exception as e:
            raise ValidationError("boxplot", str(e), line_number)


class ExportPlotCommand(Command):
    """Export the current plot to a file."""
    
    def __init__(self):
        super().__init__("export_plot", "Export the current plot to a file")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if not self.validate_params(params):
            raise ValidationError("export_plot", "Expected filename", line_number)
        
        filename = parse_quoted_string(" ".join(params))
        if not filename:
            raise ValidationError("export_plot", "Filename must be quoted", line_number)
        
        try:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Plot exported to {filename}")
        except Exception as e:
            raise ValidationError("export_plot", f"Failed to save plot: {str(e)}", line_number)
