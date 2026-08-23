"""
src/train_yield_model.py

Machine Learning Yield Model Training and Evaluation Engine
===========================================================

Trains multiple regression models (Linear Regression, Random Forest, 
Gradient Boosting, XGBoost), uses 5-fold cross-validation on the train split 
for strict model selection, evaluates on holdout test set, and saves model 
artifacts and diagnostic figures.
"""

import json
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor
from sklearn.model_selection import KFold, cross_validate
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import MODELS_DIR, RESULTS_DIR, FIGURES_DIR
from src.preprocessing import load_and_preprocess_data

def train_and_evaluate_models():
    """
    Train and compare yield prediction models.
    """
    X_train, X_test, y_train, y_test, feature_names = load_and_preprocess_data()

    candidate_models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=150, max_depth=12, random_state=42),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=150, learning_rate=0.08, max_depth=5, random_state=42),
        "XGBoost": XGBRegressor(n_estimators=150, learning_rate=0.08, max_depth=5, random_state=42)
    }

    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    model_results = []
    trained_models = {}

    print("--- 5-Fold Cross-Validation on Training Split ---")
    for name, model in candidate_models.items():
        # Perform 5-fold cross-validation solely on training set
        cv_scores = cross_validate(
            model, X_train, y_train, cv=cv,
            scoring={'mae': 'neg_mean_absolute_error', 'rmse': 'neg_root_mean_squared_error', 'r2': 'r2'}
        )
        
        cv_mae = -np.mean(cv_scores['test_mae'])
        cv_rmse = -np.mean(cv_scores['test_rmse'])
        cv_r2 = np.mean(cv_scores['test_r2'])

        # Fit model on entire training set for test set evaluation
        model.fit(X_train, y_train)
        trained_models[name] = model

        # Evaluate on holdout test set
        y_pred = model.predict(X_test)
        test_mae = mean_absolute_error(y_test, y_pred)
        test_rmse = root_mean_squared_error(y_test, y_pred)
        test_r2 = r2_score(y_test, y_pred)

        model_results.append({
            "model_name": name,
            "cv_mae": round(cv_mae, 4),
            "cv_rmse": round(cv_rmse, 4),
            "cv_r2": round(cv_r2, 4),
            "test_mae": round(test_mae, 4),
            "test_rmse": round(test_rmse, 4),
            "test_r2": round(test_r2, 4)
        })
        print(f"[{name}] CV R2: {cv_r2:.4f} | CV RMSE: {cv_rmse:.4f} || Test R2: {test_r2:.4f} | Test RMSE: {test_rmse:.4f}")

    results_df = pd.DataFrame(model_results)
    results_df.to_csv(RESULTS_DIR / "model_results.csv", index=False)

    # Select best model based on highest CV R2 score
    best_row = results_df.sort_values(by="cv_r2", ascending=False).iloc[0]
    best_model_name = best_row["model_name"]
    best_model = trained_models[best_model_name]

    print(f"\nWinner Model Selected (by CV performance): {best_model_name}")

    # Save model artifact bundle
    model_bundle = {
        "model": best_model,
        "model_name": best_model_name,
        "feature_names": feature_names,
        "metrics": best_row.to_dict()
    }
    
    model_save_path = MODELS_DIR / "yield_model.pkl"
    joblib.dump(model_bundle, model_save_path)

    metrics_save_path = MODELS_DIR / "model_metrics.json"
    with open(metrics_save_path, "w") as f:
        json.dump(best_row.to_dict(), f, indent=4)

    # Generate Figures
    _generate_evaluation_figures(results_df, best_model, best_model_name, feature_names, X_test, y_test)

    return model_bundle, results_df

def _generate_evaluation_figures(results_df, best_model, best_model_name, feature_names, X_test, y_test):
    """
    Generate and save diagnostic model figures.
    """
    sns.set_theme(style="whitegrid")

    # 1. Model Comparison Chart
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    sns.barplot(data=results_df, x="model_name", y="cv_r2", ax=ax[0], palette="viridis")
    ax[0].set_title("5-Fold Cross-Validation R² Score Comparison", fontsize=12, fontweight='bold')
    ax[0].set_ylim(0, 1.0)
    ax[0].set_xlabel("Model Architecture")
    ax[0].set_ylabel("CV R² Score")

    sns.barplot(data=results_df, x="model_name", y="cv_rmse", ax=ax[1], palette="magma")
    ax[1].set_title("5-Fold Cross-Validation RMSE Comparison (t/ha)", fontsize=12, fontweight='bold')
    ax[1].set_xlabel("Model Architecture")
    ax[1].set_ylabel("CV RMSE (t/ha)")

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "model_comparison.png", dpi=300)
    plt.close()

    # 2. Feature Importance Plot (for best tree-based model)
    if hasattr(best_model, "feature_importances_"):
        importances = best_model.feature_importances_
        feat_df = pd.DataFrame({"feature": feature_names, "importance": importances})
        feat_df = feat_df.sort_values(by="importance", ascending=False)

        plt.figure(figsize=(10, 6))
        sns.barplot(data=feat_df, x="importance", y="feature", palette="mako")
        plt.title(f"Feature Importance - Best Model ({best_model_name})", fontsize=13, fontweight='bold')
        plt.xlabel("Gini / Gain Importance")
        plt.ylabel("Agronomic Feature")
        plt.tight_layout()
        plt.savefig(FIGURES_DIR / "feature_importance.png", dpi=300)
        plt.close()

    # 3. Actual vs Predicted Scatter Plot
    y_pred = best_model.predict(X_test)
    plt.figure(figsize=(7, 6))
    plt.scatter(y_test, y_pred, alpha=0.7, color="#2b5c8f", edgecolors="k")
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label="Ideal 1:1")
    plt.title(f"Actual vs Predicted Yield ({best_model_name})", fontsize=12, fontweight='bold')
    plt.xlabel("Actual Sugarcane Yield (t/ha)")
    plt.ylabel("Predicted Sugarcane Yield (t/ha)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "actual_vs_predicted.png", dpi=300)
    plt.close()

if __name__ == "__main__":
    train_and_evaluate_models()
