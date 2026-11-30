"""
Model Training & Cross-Validation Module
Trains multiple machine learning models, performs temporal cross-validation,
evaluates error metrics, and selects the champion forecasting model.
"""

import os
import sys
import logging
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor, ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.inspection import permutation_importance
from typing import Dict, Any, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

FIGURES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "reports", "figures"
)
REPORTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "reports"
)
PROCESSED_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "processed"
)


def calculate_mape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Absolute Percentage Error (MAPE)."""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    non_zero = y_true != 0
    return np.mean(np.abs((y_true[non_zero] - y_pred[non_zero]) / y_true[non_zero])) * 100


def train_and_evaluate_models(
    X: pd.DataFrame, 
    y: pd.Series, 
    feature_names: list,
    n_splits: int = 5
) -> Tuple[pd.DataFrame, Any, str, Dict[str, Any]]:
    """
    Train multiple models using TimeSeriesSplit cross-validation,
    compare metrics, and fit the champion model.
    """
    logger.info(f"Starting model evaluation with {n_splits}-fold TimeSeriesSplit cross-validation...")

    models = {
        "HistGradientBoosting": HistGradientBoostingRegressor(max_iter=100, random_state=42),
        "RandomForest": RandomForestRegressor(n_estimators=100, max_depth=6, random_state=42),
        "ExtraTrees": ExtraTreesRegressor(n_estimators=100, max_depth=6, random_state=42),
        "RidgeRegression": Ridge(alpha=10.0)
    }

    tscv = TimeSeriesSplit(n_splits=n_splits)
    results = []
    cv_predictions = {name: [] for name in models}
    cv_actuals = []

    for name, model in models.items():
        mae_scores, rmse_scores, r2_scores, mape_scores = [], [], [], []

        for fold, (train_idx, val_idx) in enumerate(tscv.split(X)):
            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

            model.fit(X_train, y_train)
            preds = model.predict(X_val)

            mae = mean_absolute_error(y_val, preds)
            rmse = root_mean_squared_error(y_val, preds)
            r2 = r2_score(y_val, preds)
            mape = calculate_mape(y_val, preds)

            mae_scores.append(mae)
            rmse_scores.append(rmse)
            r2_scores.append(r2)
            mape_scores.append(mape)

            if name == list(models.keys())[0]:
                cv_actuals.extend(y_val.tolist())
            cv_predictions[name].extend(preds.tolist())

        results.append({
            "Model": name,
            "CV_MAE_Mean": round(np.mean(mae_scores), 2),
            "CV_MAE_Std": round(np.std(mae_scores), 2),
            "CV_RMSE_Mean": round(np.mean(rmse_scores), 2),
            "CV_RMSE_Std": round(np.std(rmse_scores), 2),
            "CV_R2_Mean": round(np.mean(r2_scores), 3),
            "CV_MAPE_Mean (%)": round(np.mean(mape_scores), 2)
        })

    leaderboard = pd.DataFrame(results).sort_values("CV_MAE_Mean", ascending=True).reset_index(drop=True)
    logger.info("Model Leaderboard (Ranked by Cross-Validated MAE):")
    logger.info("\n" + leaderboard.to_string(index=False))

    # Champion model selection
    champion_name = leaderboard.iloc[0]["Model"]
    champion_model = models[champion_name]

    # Retrain all models on full feature matrix
    fitted_models = {}
    for name, model in models.items():
        model.fit(X, y)
        fitted_models[name] = model

    # Feature Importance for Champion Model
    perm_importance = permutation_importance(champion_model, X, y, n_repeats=10, random_state=42)
    importance_df = pd.DataFrame({
        "Feature": feature_names,
        "Importance": perm_importance.importances_mean
    }).sort_values("Importance", ascending=False).reset_index(drop=True)

    # Save metrics to CSV
    metrics_path = os.path.join(PROCESSED_DIR, "model_metrics.csv")
    leaderboard.to_csv(metrics_path, index=False)
    logger.info(f"Saved leaderboard to {metrics_path}")

    # Generate Evaluation Charts
    _plot_model_diagnostics(leaderboard, cv_actuals, cv_predictions, importance_df, champion_name)

    # Generate Model Evaluation Markdown Report
    _write_evaluation_report(leaderboard, champion_name, importance_df)

    diagnostics = {
        "leaderboard": leaderboard,
        "champion_name": champion_name,
        "importance": importance_df,
        "fitted_models": fitted_models
    }

    return leaderboard, champion_model, champion_name, diagnostics


def _plot_model_diagnostics(leaderboard, actuals, cv_predictions, importance_df, champion_name):
    """Generate multi-panel figure comparing models, residual errors, and feature importance."""
    os.makedirs(FIGURES_DIR, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    sns.set_theme(style="whitegrid")

    # Panel 1: Cross-Validation MAE & RMSE Comparison
    ax1 = axes[0, 0]
    bar_width = 0.35
    x = np.arange(len(leaderboard))
    ax1.bar(x - bar_width/2, leaderboard["CV_MAE_Mean"], width=bar_width, label="Mean MAE ($)", color="#4c72b0")
    ax1.bar(x + bar_width/2, leaderboard["CV_RMSE_Mean"], width=bar_width, label="Mean RMSE ($)", color="#c44e52")
    ax1.set_xticks(x)
    ax1.set_xticklabels(leaderboard["Model"], rotation=15, ha="right", fontsize=10)
    ax1.set_title("Cross-Validation Error Comparison (Lower is Better)", fontsize=12, fontweight="bold")
    ax1.set_ylabel("Error ($)", fontsize=11)
    ax1.legend()

    # Panel 2: Champion Actual vs. Predicted Validation Trajectory
    ax2 = axes[0, 1]
    champ_preds = cv_predictions[champion_name]
    pts = range(len(actuals))
    ax2.plot(pts, actuals, label="Actual Sales ($)", color="black", marker="o", linewidth=2)
    ax2.plot(pts, champ_preds, label=f"{champion_name} Forecast ($)", color="#2ca02c", linestyle="--", marker="s", linewidth=2)
    ax2.set_title(f"Validation Set: Actual vs. {champion_name}", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Cross-Validation Fold Sample Points", fontsize=11)
    ax2.set_ylabel("Sales ($)", fontsize=11)
    ax2.legend()

    # Panel 3: Residual Error Distribution for Champion
    ax3 = axes[1, 0]
    residuals = np.array(actuals) - np.array(champ_preds)
    sns.histplot(residuals, kde=True, color="#55a868", ax=ax3, bins=12)
    ax3.axvline(0, color="red", linestyle="--", linewidth=1.5)
    ax3.set_title(f"Residual Error Distribution ({champion_name})", fontsize=12, fontweight="bold")
    ax3.set_xlabel("Residual (Actual - Predicted) ($)", fontsize=11)
    ax3.set_ylabel("Frequency", fontsize=11)

    # Panel 4: Permutation Feature Importance
    ax4 = axes[1, 1]
    top_feats = importance_df.head(8)
    sns.barplot(data=top_feats, y="Feature", x="Importance", color="#4c72b0", ax=ax4)
    ax4.set_title(f"Top Predictive Drivers ({champion_name})", fontsize=12, fontweight="bold")
    ax4.set_xlabel("Permutation Importance", fontsize=11)

    plt.tight_layout()
    chart_path = os.path.join(FIGURES_DIR, "06_model_comparison_residuals.png")
    plt.savefig(chart_path, dpi=300)
    plt.close()
    logger.info(f"Model diagnostics figure saved to {chart_path}")


def _write_evaluation_report(leaderboard: pd.DataFrame, champion_name: str, importance_df: pd.DataFrame):
    """Write comprehensive model selection report."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    report_md = f"""# Machine Learning Model Comparison & Cross-Validation Report
**Evaluation Strategy:** 5-Fold Temporal TimeSeriesSplit (Preventing Look-Ahead Leakage)  
**Champion Selected:** **{champion_name}**  

---

## 1. Cross-Validation Leaderboard

| Model | CV MAE ($) | CV RMSE ($) | CV R² Score | CV MAPE (%) |
| :--- | :--- | :--- | :--- | :--- |
"""
    for _, row in leaderboard.iterrows():
        report_md += f"| **{row['Model']}** | ${row['CV_MAE_Mean']:,.2f} (±{row['CV_MAE_Std']:.1f}) | ${row['CV_RMSE_Mean']:,.2f} | {row['CV_R2_Mean']:.3f} | {row['CV_MAPE_Mean (%)']:.2f}% |\n"

    report_md += f"""
---

## 2. Champion Model Evaluation: {champion_name}

- **Generalization Performance:** The **{champion_name}** achieved the lowest Mean Absolute Error and balanced variance across temporal folds.
- **Leakage Prevention:** Cross-validation utilized forward-chaining rolling windows (`TimeSeriesSplit`), ensuring models are only evaluated on unseen future horizons.
- **Top Predictive Features:**
"""
    for idx, row in importance_df.head(6).iterrows():
        report_md += f"  {idx+1}. **{row['Feature']}** (Importance: {row['Importance']:.4f})\n"

    report_md += """
---

## 3. Diagnostic Insights & BIPA Strategic Principles

- **Customer Service Excellence & Stock Readiness:** Reliable forecast accuracy (low MAPE) avoids stockouts during peak promotional surges while minimizing working capital tied in excess safety stock.
- **Frugality & Cost Discipline:** Accurate multi-scenario projections allow regional logistics teams to pre-position freight using slower, more economical ground shipping rather than high-cost air freight.
- **Continuous Pipeline Agility:** Automated re-training pipeline allows monthly model updates as fresh settlement data lands in SQL tables.
"""
    report_path = os.path.join(REPORTS_DIR, "model_evaluation_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_md)
    logger.info(f"Model evaluation report written to {report_path}")


if __name__ == "__main__":
    from src.data_ingestion import load_raw_dataset
    from src.data_cleaning import clean_and_transform_sales
    from src.feature_engineering import prepare_monthly_timeseries, get_feature_matrix

    raw = load_raw_dataset()
    cleaned = clean_and_transform_sales(raw)
    ts = prepare_monthly_timeseries(cleaned)
    X, y, feats = get_feature_matrix(ts)
    lb, champ, name, diag = train_and_evaluate_models(X, y, feats)
    print("Done. Champion:", name)
