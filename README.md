# 📖 Mini Data Language

A professional, extensible domain-specific language for data analysis and machine learning. Built with clean architecture, comprehensive error handling, and production-ready features.

*This project represents a collaborative effort between human creativity and AI assistance, combining domain expertise with advanced code generation capabilities.*

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🚀 Key Features

- **🎯 Simple Syntax**: English-like commands, one per line
- **🔧 Professional Architecture**: Modular design with proper separation of concerns
- **🛡️ Robust Error Handling**: Comprehensive validation and meaningful error messages
- **📊 Built-in Visualization**: Matplotlib integration with export capabilities
- **🤖 Machine Learning**: Scikit-learn integration with multiple algorithms
- **🧪 Fully Tested**: Comprehensive test suite with pytest
- **📝 Type Hints**: Full type annotation for better IDE support
- **🔄 Interactive Mode**: REPL for exploratory data analysis

---

## 📦 Installation

### From Source
```bash
git clone https://github.com/ahmed-saadallah/mini-data-lang.git
cd mini-data-lang
pip install -e .
```

### Development Installation
```bash
git clone https://github.com/ahmed-saadallah/mini-data-lang.git
cd mini-data-lang
pip install -e ".[dev]"
```

---

## 🚀 Quick Start

### Command Line Usage
```bash
# Execute a script file
python -m mini_data_lang script.mdl

# Start interactive mode
python -m mini_data_lang -i

# Execute with debug output
python -m mini_data_lang --debug script.mdl

# Show help
python -m mini_data_lang --help
```

**Windows Users**: For convenience, you can use the provided batch file:
```cmd
# Use the batch file (Windows only)
.\mdl.bat script.mdl
.\mdl.bat -i
.\mdl.bat --help
```

**Note**: If you get a "command not found" error with `mini-data-lang`, use `python -m mini_data_lang` instead. This is the most reliable way to run the package.

### Example Script
```txt
# Load and explore data
load "data.csv"
show_head 5
show_stats
info

# Data cleaning and transformation
filter salary > 30000
dropna
newcol "salary_scaled" = salary / 1000
apply "salary_scaled" lambda x: round(x, 2)

# Visualization
histogram salary_scaled
scatter age salary_scaled
bar city salary_scaled

# Machine learning
split 0.7
model type=regression target=salary_scaled features=age
predict
evaluate

# Export results
export_plot "analysis.png"
save "cleaned_data.csv"
```

---

## 📚 Command Reference

### Data Operations
| Command | Description | Example |
|---------|-------------|---------|
| `load "file.csv"` | Load CSV file | `load "data.csv"` |
| `save "file.csv"` | Save DataFrame to CSV | `save "output.csv"` |
| `show_head [n]` | Show first n rows (default 5) | `show_head 3` |
| `show_columns` | List all columns | `show_columns` |
| `show_stats` | Summary statistics | `show_stats` |
| `info` | DataFrame information | `info` |

### Data Transformation
| Command | Description | Example |
|---------|-------------|---------|
| `filter condition` | Filter rows | `filter age > 30` |
| `select col1, col2` | Select columns | `select age, salary` |
| `drop col1, col2` | Drop columns | `drop city, region` |
| `dropna` | Drop missing values | `dropna` |
| `fillna value` | Fill missing values | `fillna 0` |
| `replace "old" "new"` | Replace values | `replace "Paris" "Lyon"` |
| `newcol "name" = expr` | Create column from expression | `newcol "is_senior" = age > 40` |
| `apply "col" lambda x: ...` | Apply function to column | `apply "salary" lambda x: x*1.1` |
| `groupby col agg col2` | Group and aggregate | `groupby city mean salary` |
| `sort col [desc]` | Sort by column | `sort age desc` |

### Visualization
| Command | Description | Example |
|---------|-------------|---------|
| `histogram col` | Create histogram | `histogram salary` |
| `scatter col1 col2` | Create scatter plot | `scatter age salary` |
| `bar col1 col2` | Create bar plot | `bar city salary` |
| `boxplot col` | Create boxplot | `boxplot salary` |
| `export_plot "file.png"` | Export current plot | `export_plot "chart.png"` |

### Machine Learning
| Command | Description | Example |
|---------|-------------|---------|
| `split ratio` | Train/test split | `split 0.7` |
| `model type=... target=... features=...` | Train ML model | `model type=regression target=salary features=age,experience` |
| `predict` | Make predictions | `predict` |
| `evaluate` | Show detailed model metrics | `evaluate` |

### Supported Model Types
- `regression` - Linear Regression
- `classification` - Logistic Regression  
- `random_forest_regression` - Random Forest Regressor
- `random_forest_classification` - Random Forest Classifier

---

## 🏗️ Architecture

The project follows professional software development practices:

```
src/mini_data_lang/
├── __init__.py              # Package initialization
├── cli.py                   # Command-line interface
├── interpreter.py           # Main interpreter engine
├── exceptions.py            # Custom exception hierarchy
├── utils.py                 # Utility functions
└── commands/                # Command implementations
    ├── __init__.py          # Command framework
    ├── data_commands.py     # Data loading/saving
    ├── transform_commands.py # Data transformation
    ├── viz_commands.py      # Visualization commands
    └── ml_commands.py       # Machine learning commands

tests/                       # Comprehensive test suite
├── conftest.py             # Test configuration
├── test_data_commands.py   # Data command tests
└── ...

docs/                       # Documentation
examples/                   # Example scripts
```

### Key Design Patterns
- **Command Pattern**: Each operation is a separate command class
- **Registry Pattern**: Dynamic command registration and discovery
- **Context Pattern**: Shared execution state management
- **Factory Pattern**: Model creation based on type parameters

---

## 🧪 Testing

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=mini_data_lang

# Run specific test file
pytest tests/test_data_commands.py
```

---

## 🔧 Development

### Code Quality Tools
```bash
# Format code
black src tests

# Sort imports
isort src tests

# Type checking
mypy src

# Linting
flake8 src tests
```

### Adding New Commands

1. Create a command class inheriting from `Command`
2. Implement required methods: `execute()`, `validate_params()`
3. Register the command in `interpreter.py`
4. Add comprehensive tests

Example:
```python
class CustomCommand(Command):
    def __init__(self):
        super().__init__("custom", "Custom command description")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        # Implementation here
        pass
```

---

## � Example Use Cases

### Data Exploration
```txt
load "sales_data.csv"
info
show_stats
histogram revenue
scatter marketing_spend revenue
```

### Data Cleaning Pipeline
```txt
load "raw_data.csv"
dropna
filter revenue > 0
replace "Unknown" "N/A"
newcol "profit_margin" = (revenue - cost) / revenue
save "clean_data.csv"
```

### Machine Learning Workflow
```txt
load "customer_data.csv"
select age, income, purchase_history, target_variable
split 0.8
model type=classification target=target_variable features=age,income,purchase_history
predict
evaluate
```

### Running Examples
```bash
# Test the basic functionality
python -m mini_data_lang script.mdl

# Run a complete analysis
python -m mini_data_lang examples/complete_analysis.mdl

# Try machine learning pipeline
python -m mini_data_lang examples/ml_pipeline.mdl
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with tests
4. Run the test suite (`pytest`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Ahmed Saadallah** - Project Creator and Lead Developer
- **Claude Sonnet 3.5 (Anthropic AI)** - Architecture Design & Code Generation Assistant
- **Pandas** for data manipulation capabilities
- **Scikit-learn** for machine learning algorithms
- **Matplotlib** for visualization features
- The Python community for excellent tooling and libraries

---

**Made with ❤️ for the data science community**
**Collaborative development: Human creativity + AI assistance**
