# src/models/train.py
import pandas as pd
import numpy as np
import joblib
from typing import Tuple, Dict, Any
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, f1_score
import optuna
import sys
import os
from pathlib import Path

# Add project root to the Python path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.data.preprocessing import DataPreprocessor


def load_data(data_path: str) -> pd.DataFrame:
    """Load and return the dataset."""
    return pd.read_csv(data_path)


def prepare_data(
    df: pd.DataFrame,
    target_column: str = "stroke",
    test_size: float = 0.2,
    random_state: int = 42,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, DataPreprocessor]:
    """
    Prepare data for model training.

    Returns:
        X_train, X_test, y_train, y_test, preprocessor
    """
    # Split features and target
    X = df.drop(columns=[target_column])
    y = df[target_column]

    # Initialize and fit preprocessor
    preprocessor = DataPreprocessor()
    preprocessor.fit(X)

    # Transform data
    X_processed = preprocessor.transform(X)

    # Split into train and test sets
    X_train, X_test, y_train, y_test = train_test_split(
        X_processed, y, test_size=test_size, random_state=random_state, stratify=y
    )

    return X_train, X_test, y_train, y_test, preprocessor


def objective_xgb(trial, X_train, X_test, y_train, y_test):
    """Objective function for Optuna optimization."""
    params = {
        "n_estimators": trial.suggest_int("n_estimators", 50, 300),
        "max_depth": trial.suggest_int("max_depth", 3, 10),
        "learning_rate": trial.suggest_loguniform("learning_rate", 0.01, 0.3),
        "subsample": trial.suggest_uniform("subsample", 0.5, 1.0),
        "colsample_bytree": trial.suggest_uniform("colsample_bytree", 0.5, 1.0),
        "gamma": trial.suggest_uniform("gamma", 0, 0.5),
        "min_child_weight": trial.suggest_int("min_child_weight", 1, 10),
        "reg_alpha": trial.suggest_uniform("reg_alpha", 0, 1),
        "eval_metric": "logloss",  # Changed to logloss for better probability calibration
        "objective": "binary:logistic",  # Use binary logistic for better probability output
    }

    model = XGBRegressor(**params, random_state=42)
    model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
    y_pred = model.predict(X_test)

    # Convert continuous predictions to probabilities
    y_proba = 1 / (1 + np.exp(-y_pred))

    # Use AUC-ROC as optimization metric
    auc_roc = roc_auc_score(y_test, y_proba)
    return 1 - auc_roc  # Minimize 1-AUC to maximize AUC


def evaluate_model(model, X_test, y_test):
    """Evaluate model performance with various metrics."""
    # Get raw predictions
    y_pred_raw = model.predict(X_test)

    # Apply sigmoid for probabilities
    y_pred_proba = 1 / (1 + np.exp(-y_pred_raw))

    # Convert to binary predictions
    y_pred_class = (y_pred_proba >= 0.5).astype(int)

    # Calculate metrics
    metrics = {
        "auc_roc": roc_auc_score(y_test, y_pred_proba),
        "balanced_accuracy": balanced_accuracy_score(y_test, y_pred_class),
        "f1_score": f1_score(y_test, y_pred_class),
    }

    return metrics


def train_model(
    data_path: str,
    models_dir: str = "../models",
    target_column: str = "stroke",
    n_trials: int = 50,
) -> Dict[str, Any]:
    """
    Train and optimize XGBoost model for stroke prediction.

    Args:
        data_path: Path to the CSV data file
        models_dir: Directory to save model files
        target_column: Name of the target column
        n_trials: Number of optimization trials

    Returns:
        Dictionary with model, performance metrics, and file paths
    """
    # Create models directory if it doesn't exist
    os.makedirs(models_dir, exist_ok=True)

    # Load and prepare data
    df = load_data(data_path)
    X_train, X_test, y_train, y_test, preprocessor = prepare_data(df, target_column)

    # Optimize hyperparameters
    study = optuna.create_study(direction="minimize")
    study.optimize(
        lambda trial: objective_xgb(trial, X_train, X_test, y_train, y_test),
        n_trials=n_trials,
    )

    # Train model with best parameters
    best_params = study.best_params
    best_params.update(
        {"eval_metric": "logloss", "objective": "binary:logistic", "random_state": 42}
    )

    model = XGBRegressor(**best_params)
    model.fit(X_train, y_train)

    # Evaluate model
    metrics = evaluate_model(model, X_test, y_test)

    # Save model and preprocessing components
    model_path = os.path.join(models_dir, "xgb_model.pkl")
    scaler_path = os.path.join(models_dir, "scaler.pkl")
    encoder_path = os.path.join(models_dir, "encoder.pkl")
    feature_columns_path = os.path.join(models_dir, "feature_columns.pkl")

    joblib.dump(model, model_path)
    preprocessor.save(scaler_path, encoder_path, feature_columns_path)

    return {
        "model": model,
        "metrics": metrics,
        "model_path": model_path,
        "scaler_path": scaler_path,
        "encoder_path": encoder_path,
        "feature_columns_path": feature_columns_path,
        "best_params": best_params,
    }


# Example usage:
if __name__ == "__main__":
    result = train_model(
        data_path="../data/processed/stroke_data.csv",
        models_dir="../models",
        n_trials=50,
    )

    print(f"Model trained and saved to {result['model_path']}")
    print(f"Model performance: {result['metrics']}")
