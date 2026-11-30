"""
SQL Manager Module
Manages database initialization, Star Schema table ingestion, and analytical queries.
"""

import os
import sqlite3
import logging
import pandas as pd
from typing import Dict, Optional, Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "database", "retail_bi.db"
)
SCHEMA_SQL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "database", "schema.sql"
)
QUERIES_SQL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "database", "queries.sql"
)


class SQLManager:
    """Manages SQLite database operations, Star Schema ingestion, and SQL analytics."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def get_connection(self) -> sqlite3.Connection:
        """Create and return a database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self, schema_file: str = SCHEMA_SQL_PATH) -> None:
        """Execute DDL script to create tables and analytical views."""
        logger.info(f"Initializing database schema from {schema_file}...")
        with open(schema_file, "r", encoding="utf-8") as f:
            ddl_script = f.read()

        with self.get_connection() as conn:
            conn.executescript(ddl_script)
        logger.info("Database schema and views initialized successfully.")

    def load_star_schema(self, tables_dict: Dict[str, pd.DataFrame]) -> None:
        """Bulk load transformed pandas DataFrames into SQL tables."""
        logger.info("Loading Star Schema tables into database...")
        table_mapping = {
            "dim_customers": "dim_customer",
            "dim_products": "dim_product",
            "dim_geography": "dim_geography",
            "dim_date": "dim_date",
            "fact_sales": "fact_sales"
        }

        with self.get_connection() as conn:
            for dict_key, sql_tbl in table_mapping.items():
                if dict_key in tables_dict:
                    df = tables_dict[dict_key]
                    # Format dates for SQLite storage
                    df_to_load = df.copy()
                    for col in df_to_load.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns:
                        df_to_load[col] = df_to_load[col].dt.strftime("%Y-%m-%d")

                    df_to_load.to_sql(sql_tbl, conn, if_exists="append", index=False)
                    logger.info(f"Loaded {len(df_to_load):,} records into '{sql_tbl}'")

    def run_query(self, query: str, params: Optional[tuple] = None) -> pd.DataFrame:
        """Execute a SQL SELECT query and return results as a Pandas DataFrame."""
        with self.get_connection() as conn:
            df = pd.read_sql_query(query, conn, params=params)
        return df

    def get_monthly_summary(self) -> pd.DataFrame:
        """Fetch monthly sales summary from view."""
        return self.run_query("SELECT * FROM vw_monthly_sales_summary;")

    def get_category_profitability(self) -> pd.DataFrame:
        """Fetch category profitability breakdown from view."""
        return self.run_query("SELECT * FROM vw_category_profitability;")

    def get_yoy_growth(self) -> pd.DataFrame:
        """Calculate Year-over-Year quarterly growth."""
        sql = """
        WITH QuarterlySales AS (
            SELECT 
                d.Year,
                d.Quarter,
                d.QuarterName,
                d.Year || '-' || d.QuarterName AS Period,
                ROUND(SUM(f.Sales), 2) AS QuarterlyRevenue
            FROM fact_sales f
            JOIN dim_date d ON f.DateKey = d.DateKey
            GROUP BY d.Year, d.Quarter, d.QuarterName
        )
        SELECT 
            Year,
            QuarterName,
            Period,
            QuarterlyRevenue,
            LAG(QuarterlyRevenue, 4) OVER (ORDER BY Year, Quarter) AS RevenueSameQuarterLY,
            ROUND(
                ((QuarterlyRevenue - LAG(QuarterlyRevenue, 4) OVER (ORDER BY Year, Quarter)) / 
                NULLIF(LAG(QuarterlyRevenue, 4) OVER (ORDER BY Year, Quarter), 0)) * 100, 
                2
            ) AS YoY_Growth_Pct
        FROM QuarterlySales
        ORDER BY Year, Quarter;
        """
        return self.run_query(sql)

    def insert_forecasts(self, forecasts_df: pd.DataFrame) -> None:
        """Save machine learning forecasts into fact_forecasts table."""
        logger.info(f"Inserting {len(forecasts_df)} forecast records into fact_forecasts table...")
        with self.get_connection() as conn:
            # Recreate fact_forecasts table to ensure schema compatibility
            conn.execute("""
            CREATE TABLE IF NOT EXISTS fact_forecasts (
                ForecastID INTEGER PRIMARY KEY AUTOINCREMENT,
                ForecastDate DATE NOT NULL,
                YearMonth VARCHAR(10),
                ModelName VARCHAR(50) NOT NULL,
                Scenario VARCHAR(20) NOT NULL,
                Category VARCHAR(50) NOT NULL,
                PredictedSales REAL NOT NULL,
                LowerBoundSales REAL,
                UpperBoundSales REAL,
                ConfidenceInterval REAL,
                GeneratedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """)
            # Check if column exists, if not add it
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(fact_forecasts)")
            existing_cols = [col[1] for col in cursor.fetchall()]
            if "YearMonth" not in existing_cols:
                conn.execute("ALTER TABLE fact_forecasts ADD COLUMN YearMonth VARCHAR(10);")

            forecasts_df.to_sql("fact_forecasts", conn, if_exists="append", index=False)
        logger.info("Forecasts successfully recorded in SQL database.")


if __name__ == "__main__":
    from src.data_ingestion import load_raw_dataset
    from src.data_cleaning import clean_and_transform_sales, build_star_schema_tables

    raw = load_raw_dataset()
    cleaned = clean_and_transform_sales(raw)
    schema = build_star_schema_tables(cleaned)

    sql_mgr = SQLManager()
    sql_mgr.init_database()
    sql_mgr.load_star_schema(schema)

    yoy = sql_mgr.get_yoy_growth()
    print("YoY Growth:")
    print(yoy.tail(5))
