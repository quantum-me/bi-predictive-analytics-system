"""
Automated Pytest Suite
Validates Data Quality, Star Schema, SQL Queries, Feature Matrix, and ML Predictions.
"""

import os
import sqlite3
import pandas as pd
import pytest

from src.data_ingestion import load_raw_dataset
from src.data_cleaning import clean_and_transform_sales, build_star_schema_tables
from src.sql_manager import SQLManager
from src.feature_engineering import prepare_monthly_timeseries, get_feature_matrix
from src.model_training import train_and_evaluate_models
from src.forecast_engine import generate_future_forecasts


@pytest.fixture(scope="session")
def raw_data():
    df = load_raw_dataset()
    return df


@pytest.fixture(scope="session")
def cleaned_data(raw_data):
    return clean_and_transform_sales(raw_data)


def test_raw_data_integrity(raw_data):
    """Verify raw dataset has required columns and minimum row count."""
    assert not raw_data.empty
    assert len(raw_data) >= 9000
    for col in ["Sales", "Profit", "Quantity", "Discount", "OrderDate"]:
        assert col in raw_data.columns


def test_data_cleaning_and_kpis(cleaned_data):
    """Ensure data transformation creates valid financial KPIs and no NaN dates."""
    assert not cleaned_data["OrderDate"].isna().any()
    assert not cleaned_data["ShipDate"].isna().any()
    assert (cleaned_data["ShippingDurationDays"] >= 0).all()
    assert "ProfitMargin" in cleaned_data.columns
    assert "UnitSellingPrice" in cleaned_data.columns
    assert len(cleaned_data) == len(cleaned_data.drop_duplicates(subset=["RowID"]))


def test_star_schema_tables(cleaned_data):
    """Ensure dimension and fact tables conform to relational star schema rules."""
    tables = build_star_schema_tables(cleaned_data)
    assert "dim_customers" in tables
    assert "dim_products" in tables
    assert "dim_geography" in tables
    assert "dim_date" in tables
    assert "fact_sales" in tables

    # Primary key uniqueness
    assert tables["dim_customers"]["CustomerID"].is_unique
    assert tables["dim_products"]["ProductID"].is_unique
    assert tables["dim_date"]["DateKey"].is_unique

    # Foreign key integrity
    fact = tables["fact_sales"]
    cust_ids = set(tables["dim_customers"]["CustomerID"])
    prod_ids = set(tables["dim_products"]["ProductID"])
    date_keys = set(tables["dim_date"]["DateKey"])

    assert set(fact["CustomerID"]).issubset(cust_ids)
    assert set(fact["ProductID"]).issubset(prod_ids)
    assert set(fact["DateKey"]).issubset(date_keys)


def test_sql_manager_and_views(cleaned_data):
    """Verify SQLite database initialization and analytical queries."""
    tables = build_star_schema_tables(cleaned_data)
    sql_mgr = SQLManager()
    sql_mgr.init_database()
    sql_mgr.load_star_schema(tables)

    # Monthly Summary View
    summary = sql_mgr.get_monthly_summary()
    assert not summary.empty
    assert "TotalRevenue" in summary.columns
    assert "OverallProfitMarginPct" in summary.columns

    # YoY Growth Query
    yoy = sql_mgr.get_yoy_growth()
    assert not yoy.empty
    assert "QuarterlyRevenue" in yoy.columns


def test_feature_engineering_matrix(cleaned_data):
    """Verify temporal lag and cyclical feature engineering."""
    monthly_ts = prepare_monthly_timeseries(cleaned_data)
    assert len(monthly_ts) >= 36
    assert "Sin_Month" in monthly_ts.columns
    assert "Sales_Lag_1" in monthly_ts.columns
    assert "Rolling_Mean_3M" in monthly_ts.columns

    X, y, feats = get_feature_matrix(monthly_ts)
    assert not X.isna().any().any()
    assert not y.isna().any()
    assert len(X) == len(y)


def test_model_training_and_scenarios(cleaned_data):
    """Verify cross-validation execution and scenario projection."""
    monthly_ts = prepare_monthly_timeseries(cleaned_data)
    X, y, feats = get_feature_matrix(monthly_ts)
    leaderboard, champ_model, champ_name, diag = train_and_evaluate_models(X, y, feats, n_splits=3)

    assert not leaderboard.empty
    assert "CV_MAE_Mean" in leaderboard.columns
    assert champ_name in leaderboard["Model"].values

    # Test future forecast generation
    forecast_df = generate_future_forecasts(monthly_ts, champ_model, feats, model_name=champ_name, horizon_months=6)
    assert not forecast_df.empty
    assert set(forecast_df["Scenario"]).issuperset({"Expected", "Best Case", "Worst Case"})
    assert (forecast_df["PredictedSales"] > 0).all()
