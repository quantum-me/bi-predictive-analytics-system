"""
Feature Engineering Module for Time-Series Sales Forecasting
Constructs temporal lags, rolling statistics, seasonality indicators,
and promo drivers for machine learning models.
"""

import os
import logging
import pandas as pd
import numpy as np
from typing import Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def prepare_monthly_timeseries(clean_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate transactional records to a monthly grain with engineered features."""
    logger.info("Aggregating sales to monthly grain for predictive modeling...")
    df = clean_df.copy()
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df["YearMonth"] = df["OrderDate"].dt.to_period("M")

    # Aggregate by Month
    monthly = df.groupby("YearMonth").agg(
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Quantity=("Quantity", "sum"),
        OrderCount=("OrderID", "nunique"),
        CustomerCount=("CustomerID", "nunique"),
        AvgDiscount=("Discount", "mean")
    ).reset_index()

    monthly["Date"] = monthly["YearMonth"].dt.to_timestamp()
    monthly.sort_values("Date", inplace=True)
    monthly.reset_index(drop=True, inplace=True)

    # 1. Calendar & Cyclical Features
    monthly["Year"] = monthly["Date"].dt.year
    monthly["Month"] = monthly["Date"].dt.month
    monthly["Quarter"] = monthly["Date"].dt.quarter
    monthly["TrendIdx"] = np.arange(len(monthly))

    # Sine/Cosine cyclical encoding for 12 months
    monthly["Sin_Month"] = np.sin(2 * np.pi * monthly["Month"] / 12)
    monthly["Cos_Month"] = np.cos(2 * np.pi * monthly["Month"] / 12)

    # 2. Lag Features (Sales)
    monthly["Sales_Lag_1"] = monthly["Sales"].shift(1)    # Prior Month
    monthly["Sales_Lag_2"] = monthly["Sales"].shift(2)    # 2 Months Prior
    monthly["Sales_Lag_3"] = monthly["Sales"].shift(3)    # Prior Quarter
    monthly["Sales_Lag_12"] = monthly["Sales"].shift(12)  # Same Month Last Year (Seasonal)

    # 3. Rolling Window Statistics
    monthly["Rolling_Mean_3M"] = monthly["Sales"].shift(1).rolling(window=3).mean()
    monthly["Rolling_Std_3M"] = monthly["Sales"].shift(1).rolling(window=3).std()
    monthly["Rolling_Mean_6M"] = monthly["Sales"].shift(1).rolling(window=6).mean()

    # 4. Momentum & Growth Rates
    monthly["Sales_Growth_MoM"] = (monthly["Sales_Lag_1"] - monthly["Sales_Lag_2"]) / np.where(monthly["Sales_Lag_2"] != 0, monthly["Sales_Lag_2"], 1)

    logger.info(f"Engineered time-series dataset: {monthly.shape[0]} months, {monthly.shape[1]} features.")
    return monthly


def get_feature_matrix(monthly_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series, list]:
    """Drop NaN warm-up rows from lags and return X, y, and feature column names."""
    feature_cols = [
        "Month", "Quarter", "TrendIdx", "Sin_Month", "Cos_Month",
        "Sales_Lag_1", "Sales_Lag_2", "Sales_Lag_3", "Sales_Lag_12",
        "Rolling_Mean_3M", "Rolling_Std_3M", "Rolling_Mean_6M",
        "AvgDiscount", "OrderCount", "CustomerCount"
    ]
    # Drop rows that don't have lag 12 warm-up
    valid_df = monthly_df.dropna(subset=feature_cols).copy()
    X = valid_df[feature_cols]
    y = valid_df["Sales"]
    return X, y, feature_cols


if __name__ == "__main__":
    from src.data_ingestion import load_raw_dataset
    from src.data_cleaning import clean_and_transform_sales

    raw = load_raw_dataset()
    cleaned = clean_and_transform_sales(raw)
    ts = prepare_monthly_timeseries(cleaned)
    X, y, feats = get_feature_matrix(ts)
    print("Features shape:", X.shape, "Target shape:", y.shape)
    print("Feature columns:", feats)
