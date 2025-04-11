# src/models/predict.py
import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Union

class StrokePredictionModel:
    def __init__(self, model_path=None):
        """Initialize the prediction model with the path to the saved model."""
        self.model = None
        if model_path:
            self.model = joblib.load(model_path)
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Make predictions using the loaded model."""
        if self.model is None:
            raise ValueError("Model not loaded. Load the model first using load() method.")
        
        # Get raw model predictions
        raw_predictions = self.model.predict(X)
        
        # For regression model used in classification, apply sigmoid to get probabilities
        probabilities = 1 / (1 + np.exp(-raw_predictions))
        
        return probabilities
    
    def predict_class(self, X: pd.DataFrame, threshold: float = 0.5) -> np.ndarray:
        """Make binary class predictions using the loaded model."""
        probabilities = self.predict(X)
        return (probabilities >= threshold).astype(int)
    
    def save(self, model_path):
        """Save the model to disk."""
        if self.model:
            joblib.dump(self.model, model_path)
    
    @classmethod
    def load(cls, model_path):
        """Load a model from disk."""
        return cls(model_path=model_path)