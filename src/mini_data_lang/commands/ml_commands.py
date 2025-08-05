"""
Machine learning commands.
"""

from typing import List
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import classification_report, mean_squared_error, accuracy_score, r2_score

from . import Command, ExecutionContext
from ..exceptions import ValidationError, DataNotLoadedError, ModelNotTrainedError
from ..utils import parse_key_value_params, parse_column_list, validate_column_exists


class SplitCommand(Command):
    """Split data into training and testing sets."""
    
    def __init__(self):
        super().__init__("split", "Split data into training and testing sets")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("split", "Expected train ratio (e.g., 0.7)", line_number)
        
        try:
            ratio = float(params[0])
            if not 0 < ratio < 1:
                raise ValidationError("split", "Ratio must be between 0 and 1", line_number)
            
            context.df, context.df_test = train_test_split(
                context.df, 
                test_size=1-ratio, 
                random_state=42
            )
            
            print(f"Data split: train {len(context.df)} rows, test {len(context.df_test)} rows")
            
        except ValueError as e:
            if "could not convert" in str(e):
                raise ValidationError("split", "Ratio must be a number", line_number)
            raise ValidationError("split", str(e), line_number)
        except Exception as e:
            raise ValidationError("split", str(e), line_number)


class ModelCommand(Command):
    """Train a machine learning model."""
    
    def __init__(self):
        super().__init__("model", "Train a machine learning model")
    
    def validate_params(self, params: List[str]) -> bool:
        return len(params) >= 1
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.df is None:
            raise DataNotLoadedError(line_number)
        
        if not self.validate_params(params):
            raise ValidationError("model", "Expected parameters: type=... target=... features=...", line_number)
        
        param_text = " ".join(params)
        params_dict = parse_key_value_params(param_text)
        
        model_type = params_dict.get("type")
        target = params_dict.get("target")
        features_text = params_dict.get("features", "")
        
        if not model_type:
            raise ValidationError("model", "Missing 'type' parameter", line_number)
        if not target:
            raise ValidationError("model", "Missing 'target' parameter", line_number)
        if not features_text:
            raise ValidationError("model", "Missing 'features' parameter", line_number)
        
        features = parse_column_list(features_text)
        
        # Validate columns exist
        validate_column_exists(context.df, target, line_number)
        for feature in features:
            validate_column_exists(context.df, feature, line_number)
        
        try:
            # Create model based on type
            if model_type == "regression":
                context.model = LinearRegression()
            elif model_type == "classification":
                context.model = LogisticRegression(max_iter=1000)
            elif model_type == "random_forest_regression":
                context.model = RandomForestRegressor(random_state=42)
            elif model_type == "random_forest_classification":
                context.model = RandomForestClassifier(random_state=42)
            else:
                raise ValidationError(
                    "model", 
                    "Supported types: regression, classification, random_forest_regression, random_forest_classification", 
                    line_number
                )
            
            # Prepare data and train
            X = context.df[features]
            y = context.df[target]
            
            context.model.fit(X, y)
            
            # Store model metadata
            context.model.feature_names_in_ = features
            context.model.target_name_ = target
            context.model.model_type_ = model_type
            
            print(f"Model trained: {model_type}")
            print(f"Features: {features}")
            print(f"Target: {target}")
            
            # Show basic performance on training data
            if model_type in ["regression", "random_forest_regression"]:
                train_score = context.model.score(X, y)
                print(f"Training R² score: {train_score:.4f}")
            else:
                train_score = context.model.score(X, y)
                print(f"Training accuracy: {train_score:.4f}")
                
        except Exception as e:
            raise ValidationError("model", str(e), line_number)


class PredictCommand(Command):
    """Make predictions using the trained model."""
    
    def __init__(self):
        super().__init__("predict", "Make predictions using the trained model")
    
    def validate_params(self, params: List[str]) -> bool:
        return True
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.model is None:
            raise ModelNotTrainedError(line_number)
        
        if context.df_test is None:
            raise ValidationError("predict", "No test data available. Use 'split' command first", line_number)
        
        try:
            features = context.model.feature_names_in_
            X_test = context.df_test[features]
            y_test = context.df_test[context.model.target_name_] if context.model.target_name_ in context.df_test.columns else None
            
            predictions = context.model.predict(X_test)
            
            print("Predictions on test set:")
            print(predictions[:10] if len(predictions) > 10 else predictions)
            
            if len(predictions) > 10:
                print(f"... ({len(predictions)} total predictions)")
            
            # Show performance metrics if we have true labels
            if y_test is not None:
                print("\nModel Performance:")
                
                if context.model.model_type_ in ["regression", "random_forest_regression"]:
                    mse = mean_squared_error(y_test, predictions)
                    r2 = r2_score(y_test, predictions)
                    print(f"Mean Squared Error: {mse:.4f}")
                    print(f"R² Score: {r2:.4f}")
                else:
                    accuracy = accuracy_score(y_test, predictions)
                    print(f"Accuracy: {accuracy:.4f}")
                    print("\nClassification Report:")
                    print(classification_report(y_test, predictions))
            
        except Exception as e:
            raise ValidationError("predict", str(e), line_number)


class EvaluateCommand(Command):
    """Evaluate model performance with detailed metrics."""
    
    def __init__(self):
        super().__init__("evaluate", "Evaluate model performance with detailed metrics")
    
    def validate_params(self, params: List[str]) -> bool:
        return True
    
    def execute(self, params: List[str], context: ExecutionContext, line_number: int) -> None:
        if context.model is None:
            raise ModelNotTrainedError(line_number)
        
        if context.df_test is None:
            raise ValidationError("evaluate", "No test data available. Use 'split' command first", line_number)
        
        try:
            features = context.model.feature_names_in_
            X_test = context.df_test[features]
            y_test = context.df_test[context.model.target_name_]
            
            predictions = context.model.predict(X_test)
            
            print("=== Model Evaluation ===")
            print(f"Model Type: {context.model.model_type_}")
            print(f"Features: {features}")
            print(f"Target: {context.model.target_name_}")
            print(f"Test Set Size: {len(X_test)} samples")
            
            if context.model.model_type_ in ["regression", "random_forest_regression"]:
                mse = mean_squared_error(y_test, predictions)
                rmse = mse ** 0.5
                r2 = r2_score(y_test, predictions)
                
                print(f"\nRegression Metrics:")
                print(f"Mean Squared Error: {mse:.4f}")
                print(f"Root Mean Squared Error: {rmse:.4f}")
                print(f"R² Score: {r2:.4f}")
                
            else:
                accuracy = accuracy_score(y_test, predictions)
                
                print(f"\nClassification Metrics:")
                print(f"Accuracy: {accuracy:.4f}")
                print(f"\nDetailed Classification Report:")
                print(classification_report(y_test, predictions))
            
        except Exception as e:
            raise ValidationError("evaluate", str(e), line_number)
