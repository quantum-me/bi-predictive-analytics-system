"""
Data Ingestion Module
Handles loading, downloading, and validating real-world retail sales dataset.
"""

import os
import logging
import urllib.request
import pandas as pd
from typing import Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PRIMARY_DATASET_URL = (
    "https://raw.githubusercontent.com/Michel-Nguegang/"
    "PROJECT-PORTFOLIO--Superstore-Sales-SQL-Data-Analysis/main/"
    "encoded-Sample%20-%20Superstore%20-%20Modified%20-.csv"
)

RAW_DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data", "raw", "superstore_raw.csv"
)

EXPECTED_COLUMNS = [
    "RowID", "OrderID", "OrderDate", "ShipDate", "ShipMode",
    "CustomerID", "CustomerName", "Segment", "Country", "City",
    "State", "PostalCode", "Region", "ProductID", "Category",
    "SubCategory", "ProductName", "Sales", "Quantity", "Discount", "Profit"
]


def download_dataset(url: str = PRIMARY_DATASET_URL, output_path: str = RAW_DATA_PATH) -> str:
    """Download the public Superstore dataset to local storage if not already present."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
        logger.info(f"Dataset already exists at: {output_path} ({os.path.getsize(output_path):,} bytes)")
        return output_path

    logger.info(f"Downloading real-world retail sales dataset from: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=30) as resp, open(output_path, "wb") as f:
        f.write(resp.read())
    logger.info(f"Dataset successfully downloaded to: {output_path}")
    return output_path


def load_raw_dataset(file_path: Optional[str] = None) -> pd.DataFrame:
    """Load and validate the raw retail dataset into a Pandas DataFrame."""
    target_path = file_path or RAW_DATA_PATH
    if not os.path.exists(target_path):
        download_dataset(output_path=target_path)

    try:
        df = pd.read_csv(target_path, encoding="latin1")
    except UnicodeDecodeError:
        df = pd.read_csv(target_path, encoding="utf-8")

    # Clean header whitespace
    df.columns = [col.strip().replace(" ", "").replace("-", "") for col in df.columns]

    # Normalize expected column names
    col_mapping = {
        "Row.ID": "RowID", "Row_ID": "RowID",
        "Order.ID": "OrderID", "Order_ID": "OrderID",
        "Order.Date": "OrderDate", "Order_Date": "OrderDate",
        "Ship.Date": "ShipDate", "Ship_Date": "ShipDate",
        "Ship.Mode": "ShipMode", "Ship_Mode": "ShipMode",
        "Customer.ID": "CustomerID", "Customer_ID": "CustomerID",
        "Customer.Name": "CustomerName", "Customer_Name": "CustomerName",
        "Postal.Code": "PostalCode", "Postal_Code": "PostalCode",
        "Product.ID": "ProductID", "Product_ID": "ProductID",
        "Sub.Category": "SubCategory", "Sub_Category": "SubCategory",
        "Product.Name": "ProductName", "Product_Name": "ProductName"
    }
    df.rename(columns=col_mapping, inplace=True)

    logger.info(f"Raw dataset loaded: {df.shape[0]:,} rows and {df.shape[1]} columns.")
    return df


if __name__ == "__main__":
    df = load_raw_dataset()
    print(df.head(3))
