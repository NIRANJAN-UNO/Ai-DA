"""
src/preprocessing.py

Data Preprocessing Pipeline for Sugarcane Yield Modeling
=========================================================

Handles feature selection, train/test splitting, normalization/scaling,
and saving preprocessed datasets for reproducible model training.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import DATA_DIR

FEATURE_COLUMNS = [
    "soil_pH",
    "soil_nitrogen",
    "soil_phosphorus",
    "soil_potassium",
    "soil_moisture",
    "temperature",
    "rainfall",
    "humidity",
    "crop_age_days",
    "NDVI",
    "nitrogen_fertilizer_kg_ha",
    "irrigation_mm"
]

TARGET_COLUMN = "sugarcane_yield_t_ha"

def load_and_preprocess_data(dataset_path: Path = None, test_size: float = 0.2, random_state: int = 42):
    """
    Load raw CSV data, perform preprocessing, and split into train and test sets.
    """
    if dataset_path is None:
        dataset_path = DATA_DIR / "sugarcane_dataset.csv"

    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found at {dataset_path}. Please run data_generator.py first.")

    df = pd.read_csv(dataset_path)

    # Check missing values
    if df.isnull().sum().sum() > 0:
        df = df.fillna(df.median(numeric_only=True))

    X = df[FEATURE_COLUMNS].copy()
    y = df[TARGET_COLUMN].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    processed_df = df[FEATURE_COLUMNS + [TARGET_COLUMN]].copy()
    processed_df.to_csv(DATA_DIR / "processed_dataset.csv", index=False)

    return X_train, X_test, y_train, y_test, FEATURE_COLUMNS

if __name__ == "__main__":
    X_train, X_test, y_train, y_test, features = load_and_preprocess_data()
    print(f"Preprocessed dataset loaded successfully. Features: {len(features)}")
    print(f"Train set: {X_train.shape[0]} rows, Test set: {X_test.shape[0]} rows.")
