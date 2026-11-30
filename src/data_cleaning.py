"""
Data Cleaning and Transformation Pipeline
Cleans raw sales records, calculates key business KPIs, and generates Star Schema tables.
"""

import os
import logging
import pandas as pd
import numpy as np
from typing import Dict, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROCESSED_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "processed"
)


def clean_and_transform_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Perform enterprise-grade data cleaning, deduplication, and KPI feature enrichment."""
    logger.info("Initiating data cleaning and transformation pipeline...")
    data = df.copy()

    # 1. Deduplication
    initial_count = len(data)
    data.drop_duplicates(subset=["RowID"], inplace=True)
    if len(data) < initial_count:
        logger.info(f"Removed {initial_count - len(data)} duplicate rows.")

    # 2. Datetime Parsing
    data["OrderDate"] = pd.to_datetime(data["OrderDate"], errors="coerce")
    data["ShipDate"] = pd.to_datetime(data["ShipDate"], errors="coerce")

    # Drop invalid dates if any
    data.dropna(subset=["OrderDate", "ShipDate"], inplace=True)

    # 3. Fulfillment Metrics
    data["ShippingDurationDays"] = (data["ShipDate"] - data["OrderDate"]).dt.days
    data["ShippingDurationDays"] = data["ShippingDurationDays"].clip(lower=0)

    # 4. Financial KPI Calculations
    data["Sales"] = data["Sales"].astype(float).round(2)
    data["Profit"] = data["Profit"].astype(float).round(2)
    data["Discount"] = data["Discount"].astype(float).round(4)
    data["Quantity"] = data["Quantity"].astype(int)

    # Avoid zero-division in pricing & margin calculations
    safe_quantity = np.where(data["Quantity"] > 0, data["Quantity"], 1)
    safe_sales = np.where(data["Sales"] != 0, data["Sales"], 0.0001)

    data["UnitSellingPrice"] = (data["Sales"] / safe_quantity).round(2)
    data["UnitProfit"] = (data["Profit"] / safe_quantity).round(2)
    data["ProfitMargin"] = ((data["Profit"] / safe_sales) * 100).round(2)

    # Gross revenue before discount
    safe_disc_factor = np.where(data["Discount"] < 1.0, 1.0 - data["Discount"], 1.0)
    data["EstimatedGrossSales"] = (data["Sales"] / safe_disc_factor).round(2)
    data["DiscountAmount"] = (data["EstimatedGrossSales"] - data["Sales"]).round(2)

    # 5. Temporal Features
    data["OrderYear"] = data["OrderDate"].dt.year
    data["OrderQuarter"] = data["OrderDate"].dt.quarter
    data["OrderMonth"] = data["OrderDate"].dt.month
    data["OrderMonthName"] = data["OrderDate"].dt.strftime("%b")
    data["OrderYearMonth"] = data["OrderDate"].dt.strftime("%Y-%m")
    data["OrderDayOfWeek"] = data["OrderDate"].dt.dayofweek
    data["OrderDayName"] = data["OrderDate"].dt.strftime("%A")
    data["IsWeekend"] = data["OrderDayOfWeek"].isin([5, 6]).astype(int)

    # Sort sequentially
    data.sort_values(by=["OrderDate", "OrderID", "RowID"], inplace=True)
    data.reset_index(drop=True, inplace=True)

    logger.info(f"Transformation complete. Clean records: {len(data):,}")
    return data


def build_star_schema_tables(clean_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """Decompose flat dataset into relational Star Schema dimension and fact tables."""
    logger.info("Building Star Schema relational dimension and fact tables...")

    # 1. Dim_Customer
    dim_customer = clean_df[["CustomerID", "CustomerName", "Segment"]].drop_duplicates(subset=["CustomerID"]).copy()
    dim_customer.sort_values("CustomerID", inplace=True)

    # 2. Dim_Product
    dim_product = clean_df[["ProductID", "ProductName", "Category", "SubCategory"]].drop_duplicates(subset=["ProductID"]).copy()
    dim_product.sort_values("ProductID", inplace=True)

    # 3. Dim_Geography
    dim_geography = clean_df[["PostalCode", "City", "State", "Region", "Country"]].drop_duplicates(subset=["PostalCode", "City", "State"]).copy()
    dim_geography.sort_values(["State", "City"], inplace=True)

    # 4. Dim_Date
    min_date = clean_df["OrderDate"].min()
    max_date = clean_df["OrderDate"].max()
    full_date_range = pd.date_range(start=min_date, end=max_date, freq="D")
    dim_date = pd.DataFrame({"Date": full_date_range})
    dim_date["DateKey"] = dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["Year"] = dim_date["Date"].dt.year
    dim_date["Quarter"] = dim_date["Date"].dt.quarter
    dim_date["QuarterName"] = "Q" + dim_date["Quarter"].astype(str)
    dim_date["Month"] = dim_date["Date"].dt.month
    dim_date["MonthName"] = dim_date["Date"].dt.strftime("%B")
    dim_date["MonthShort"] = dim_date["Date"].dt.strftime("%b")
    dim_date["YearMonth"] = dim_date["Date"].dt.strftime("%Y-%m")
    dim_date["WeekOfYear"] = dim_date["Date"].dt.isocalendar().week.astype(int)
    dim_date["DayOfWeek"] = dim_date["Date"].dt.dayofweek
    dim_date["DayName"] = dim_date["Date"].dt.strftime("%A")
    dim_date["IsWeekend"] = dim_date["DayOfWeek"].isin([5, 6]).astype(int)

    # 5. Fact_Sales
    fact_sales = clean_df[[
        "RowID", "OrderID", "OrderDate", "ShipDate", "ShipMode",
        "CustomerID", "ProductID", "PostalCode", "Sales", "Quantity",
        "Discount", "Profit", "ShippingDurationDays", "ProfitMargin",
        "UnitSellingPrice", "DiscountAmount"
    ]].copy()
    fact_sales["DateKey"] = fact_sales["OrderDate"].dt.strftime("%Y%m%d").astype(int)

    tables = {
        "clean_sales": clean_df,
        "dim_customers": dim_customer,
        "dim_products": dim_product,
        "dim_geography": dim_geography,
        "dim_date": dim_date,
        "fact_sales": fact_sales
    }

    # Save to processed directory
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    for name, tbl in tables.items():
        out_csv = os.path.join(PROCESSED_DIR, f"{name}.csv")
        tbl.to_csv(out_csv, index=False)
        logger.info(f"Saved {name}.csv -> {tbl.shape[0]:,} rows, {tbl.shape[1]} cols")

    return tables


if __name__ == "__main__":
    from src.data_ingestion import load_raw_dataset
    raw = load_raw_dataset()
    cleaned = clean_and_transform_sales(raw)
    schema_tables = build_star_schema_tables(cleaned)
