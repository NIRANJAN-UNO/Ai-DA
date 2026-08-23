"""
src/yield_prediction.py

Yield Prediction Module
=======================

Wraps the trained machine learning model to provide predictions for virtual sugarcane fields
or arbitrary feature vectors.
"""

import joblib
import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import MODELS_DIR

class SugarcaneYieldPredictor:
    """
    Inference interface for sugarcane yield prediction model.
    """
    def __init__(self, model_path: Path = None):
        if model_path is None:
            model_path = MODELS_DIR / "yield_model.pkl"
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found at {model_path}. Train the model first.")
        
        bundle = joblib.load(model_path)
        self.model = bundle["model"]
        self.model_name = bundle["model_name"]
        self.feature_names = bundle["feature_names"]
        self.metrics = bundle.get("metrics", {})

    def predict(self, feature_dict_or_df) -> float:
        """
        Predict yield in tonnes/ha given input features (dict or DataFrame).
        """
        if isinstance(feature_dict_or_df, dict):
            # Ensure all required features exist, fill with default medians if missing
            row = {}
            for col in self.feature_names:
                row[col] = feature_dict_or_df.get(col, 0.0)
            df_in = pd.DataFrame([row])
        elif isinstance(feature_dict_or_df, pd.DataFrame):
            df_in = feature_dict_or_df[self.feature_names].copy()
        else:
            raise ValueError("Input must be a dictionary or pandas DataFrame.")

        pred = self.model.predict(df_in)
        if isinstance(feature_dict_or_df, dict):
            return float(np.round(pred[0], 2))
        return np.round(pred, 2)

if __name__ == "__main__":
    predictor = SugarcaneYieldPredictor()
    sample_input = {
        "soil_pH": 6.5,
        "soil_nitrogen": 45.0,
        "soil_phosphorus": 30.0,
        "soil_potassium": 150.0,
        "soil_moisture": 30.0,
        "temperature": 28.0,
        "rainfall": 1000.0,
        "humidity": 65.0,
        "crop_age_days": 360,
        "NDVI": 0.75,
        "nitrogen_fertilizer_kg_ha": 180.0,
        "irrigation_mm": 150.0
    }
    yield_pred = predictor.predict(sample_input)
    print(f"Predicted Sugarcane Yield: {yield_pred} tonnes/ha (Model: {predictor.model_name})")
