"""
Master Pipeline Runner
Executes the end-to-end Business Intelligence & Predictive Analytics System in a single run.
"""

import os
import sys
import time
import logging
from tabulate import tabulate

# Ensure project root in sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.data_ingestion import load_raw_dataset
from src.data_cleaning import clean_and_transform_sales, build_star_schema_tables
from src.sql_manager import SQLManager
from src.eda import run_eda
from src.feature_engineering import prepare_monthly_timeseries, get_feature_matrix
from src.model_training import train_and_evaluate_models
from src.forecast_engine import generate_future_forecasts
from src.business_insights import (
    compute_safety_stock_recommendations,
    analyze_discount_policy_impact,
    generate_business_decision_brief
)
from dashboards.excel.generate_excel_model import create_excel_model

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("PipelineRunner")


def run_full_pipeline():
    """Execute complete end-to-end analytics workflow."""
    start_time = time.time()
    print("=" * 80)
    print("[+] LAUNCHING BUSINESS INTELLIGENCE & PREDICTIVE ANALYTICS PIPELINE")
    print("    Enterprise Sales Forecasting & Decision Support System")
    print("=" * 80)

    # Step 1: Ingestion
    print("\n[1/8] Ingesting Public Real-World Retail Dataset...")
    raw_df = load_raw_dataset()
    print(f"      [OK] Ingested {len(raw_df):,} raw records.")

    # Step 2: Cleaning & Star Schema
    print("\n[2/8] Cleaning & Transforming Data (Star Schema Modeling)...")
    clean_df = clean_and_transform_sales(raw_df)
    schema_tables = build_star_schema_tables(clean_df)
    print(f"      [OK] Generated {len(schema_tables)} relational tables (Fact & Dimensions).")

    # Step 3: SQL Database Setup
    print("\n[3/8] Populating SQLite Star Schema Database & Analytical Views...")
    sql_mgr = SQLManager()
    sql_mgr.init_database()
    sql_mgr.load_star_schema(schema_tables)
    yoy_df = sql_mgr.get_yoy_growth()
    print(f"      [OK] Database loaded. Latest YoY Quarterly Growth: {yoy_df['YoY_Growth_Pct'].iloc[-1]}%")

    # Step 4: Exploratory Data Analysis
    print("\n[4/8] Generating Exploratory Data Analysis & Executive Charts...")
    eda_stats = run_eda(clean_df)
    print(f"      [OK] EDA complete. Total Revenue: ${eda_stats['kpis']['Total Sales ($)']:,.2f}")

    # Step 5: Feature Engineering
    print("\n[5/8] Constructing Time-Series Lag & Seasonal Feature Matrix...")
    monthly_ts = prepare_monthly_timeseries(clean_df)
    X, y, feature_names = get_feature_matrix(monthly_ts)
    print(f"      [OK] Feature matrix constructed: {X.shape[0]} months x {X.shape[1]} features.")

    # Step 6: Model Training & Cross-Validation
    print("\n[6/8] Training Multiple ML Models with 5-Fold TimeSeriesSplit Cross-Validation...")
    leaderboard, champion_model, champion_name, diagnostics = train_and_evaluate_models(X, y, feature_names)
    print(f"      [OK] Champion Model Selected: {champion_name}")

    # Step 7: Forecast Engine & Scenarios
    print("\n[7/8] Generating 12-Month Sales Projections & Scenario Modeling (Expected, Best, Worst)...")
    forecast_df = generate_future_forecasts(monthly_ts, champion_model, feature_names, model_name=champion_name)
    sql_mgr.insert_forecasts(forecast_df)
    print(f"      [OK] Generated {len(forecast_df)} forecast scenario data points and wrote back to SQL.")

    # Step 8: Excel Model & Business Decision Brief
    print("\n[8/8] Generating Excel Analytical Workbook & Amazon Decision Brief...")
    excel_path = create_excel_model()
    inv_df = compute_safety_stock_recommendations(clean_df)
    disc_analysis = analyze_discount_policy_impact(clean_df)
    brief_path = generate_business_decision_brief(clean_df, forecast_df, inv_df, disc_analysis)
    print(f"      [OK] Formatted Excel Model saved to: {excel_path}")
    print(f"      [OK] Executive Decision Brief saved to: {brief_path}")

    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print(f"[SUCCESS] PIPELINE COMPLETED SUCCESSFULLY IN {elapsed:.2f} SECONDS")
    print("=" * 80)

    # Print Leaderboard Summary
    print("\n[LEADERBOARD] MACHINE LEARNING MODEL RANKING:")
    print(tabulate(leaderboard, headers="keys", tablefmt="grid", showindex=False))

    # Print Guidance Summary
    expected_sales = forecast_df[
        (forecast_df["Category"] == "All Categories") & 
        (forecast_df["Scenario"] == "Expected")
    ]["PredictedSales"].sum()
    print(f"\n[FORECAST] 12-MONTH FORWARD GUIDANCE: ${expected_sales:,.2f}")
    print("\n[NEXT STEPS]:")
    print("   1. Launch Streamlit Web App:  streamlit run dashboards/app.py")
    print("   2. Review Excel Model:        reports/sales_forecasting_model.xlsx")
    print("   3. Import into Power BI:      Follow dashboards/power_bi/POWER_BI_GUIDE.md")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_full_pipeline()
