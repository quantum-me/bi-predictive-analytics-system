# Power BI Sales Forecasting & BI Implementation Guide
**Based on Enterprise BI Best Practices & accoTOOL Planning Architecture**

This guide provides instructions to import the project's **Star Schema dataset**, configure table relationships, establish **DAX measures**, and build the **Sales Forecasting & Scenario Dashboard** in Microsoft Power BI Desktop.

---

## 1. Architecture Overview & Data Model

The data model follows an optimized **Star Schema (Kimball Methodology)**:

```
                  +-------------------+
                  |   dim_customer    |
                  +-------------------+
                  | CustomerID (PK)   |
                  +---------+---------+
                            | 1
                            |
                            | *
+-------------------+     +---------------------+     +--------------------+
|    dim_product    |     |     fact_sales      |     |    dim_geography   |
+-------------------+     +---------------------+     +--------------------+
| ProductID (PK)    |1---*| RowID (PK)          |*---1| PostalCode (PK)    |
+-------------------+     | CustomerID (FK)     |     +--------------------+
                          | ProductID (FK)      |
                          | DateKey (FK)        |
                          | PostalCode (FK)     |
                          | Sales, Profit, Qty  |
                          +----------+----------+
                                     | *
                                     |
                                     | 1
                          +----------+----------+
                          |      dim_date       |
                          +---------------------+
                          | DateKey (PK)        |
                          | Date, Year, Month   |
                          +----------+----------+
                                     | 1
                                     |
                                     | *
                          +----------+----------+
                          |   fact_forecasts    |
                          +---------------------+
                          | ForecastDate (FK)   |
                          | Scenario, Category  |
                          | PredictedSales      |
                          +---------------------+
```

---

## 2. Step 1: Connecting Data to Power BI

You can connect Power BI to the project using either of the two methods below:

### Option A: Import Processed CSVs (Fastest)
1. Open **Power BI Desktop**.
2. Click **Get Data** $\rightarrow$ **Text/CSV**.
3. Navigate to `data/processed/` and import the following 6 tables:
   - `fact_sales.csv`
   - `dim_date.csv`
   - `dim_products.csv`
   - `dim_customers.csv`
   - `dim_geography.csv`
   - `sales_forecasts.csv` (name table `fact_forecasts`)
4. Click **Transform Data** (Power Query) to ensure data types:
   - `OrderDate`, `ShipDate`, `Date`, `ForecastDate` $\rightarrow$ `Date`
   - `Sales`, `Profit`, `Discount`, `PredictedSales` $\rightarrow$ `Decimal Number`
   - `Quantity`, `RowID`, `DateKey` $\rightarrow$ `Whole Number`
5. Click **Close & Apply**.

### Option B: Direct SQLite Database Connection
1. In Power BI, click **Get Data** $\rightarrow$ **ODBC** (select SQLite3 ODBC Driver) or use **Python Script**:
```python
import sqlite3
import pandas as pd
conn = sqlite3.connect(r"C:\Users\Pushmitha\.gemini\antigravity\scratch\Business-Intelligence-Predictive-Analytics-System\database\retail_bi.db")
fact_sales = pd.read_sql_query("SELECT * FROM fact_sales", conn)
dim_date = pd.read_sql_query("SELECT * FROM dim_date", conn)
dim_product = pd.read_sql_query("SELECT * FROM dim_product", conn)
dim_customer = pd.read_sql_query("SELECT * FROM dim_customer", conn)
fact_forecasts = pd.read_sql_query("SELECT * FROM fact_forecasts", conn)
```

---

## 3. Step 2: Configure Relationships (Model View)

In the **Model View**, establish the following **1-to-many ($1 \rightarrow *)$ single direction** relationships:
1. `dim_customer[CustomerID]` $\rightarrow$ `fact_sales[CustomerID]`
2. `dim_product[ProductID]` $\rightarrow$ `fact_sales[ProductID]`
3. `dim_date[DateKey]` $\rightarrow$ `fact_sales[DateKey]`
4. `dim_geography[PostalCode]` $\rightarrow$ `fact_sales[PostalCode]` (set cross filter to single)
5. `dim_date[Date]` $\rightarrow$ `fact_forecasts[ForecastDate]` (inactive or active based on modeling preference)

Mark `dim_date` as a **Date Table**:
- Right click `dim_date` $\rightarrow$ **Mark as Date Table** $\rightarrow$ select `Date` column.

---

## 4. Step 3: Add DAX Measures

1. Create a dedicated **Measures Table**:
   - In Home tab $\rightarrow$ click **Enter Data** $\rightarrow$ Table Name: `_Measures` $\rightarrow$ Load.
2. Open `dashboards/power_bi/dax_measures.dax`.
3. Copy and create the primary measures:
   - **`Total Sales`**, **`Total Profit`**, **`Profit Margin %`**
   - **`Sales Last Year (LY)`**, **`Sales YoY Growth %`**
   - **`Expected Forecast`**, **`Best Case Forecast (+15%)`**, **`Worst Case Forecast (-15%)`**
   - **`Forecast Accuracy (MAPE %)`**

---

## 5. Step 4: Report Visual Canvas Layout

### Page 1: Executive Revenue & Demand Forecasting
1. **Header & Slicers (Top Ribbon):**
   - Date range slicer (`dim_date[Date]`)
   - Region slicer (`dim_geography[Region]`)
   - Category slicer (`dim_product[Category]`)
   - **Scenario Slicer** (`fact_forecasts[Scenario]`): Radio buttons for *Expected*, *Best Case*, *Worst Case*.
2. **KPI Card Visuals (Row 1):**
   - Card 1: `[Total Sales]`
   - Card 2: `[Total Profit]`
   - Card 3: `[Profit Margin %]`
   - Card 4: `[Sales YoY Growth %]`
   - Card 5: `[Selected Scenario Forecast]`
3. **Main Forecasting Chart (Center):**
   - **Visual:** Line Chart.
   - **X-Axis:** `dim_date[YearMonth]` or `dim_date[Date]`.
   - **Values:** `[Total Sales]`, `[Expected Forecast]`, `[Best Case Forecast (+15%)]`, `[Worst Case Forecast (-15%)]`.
   - **Formatting:** Actuals as solid navy blue; Expected forecast as dashed forest green; Best case as dotted amber; Worst case as dotted crimson.
4. **Category Breakdown (Bottom Left):**
   - **Visual:** Clustered Bar Chart.
   - **Y-Axis:** `dim_product[SubCategory]`.
   - **X-Axis:** `[Total Sales]`.
   - **Color saturation / Data label:** `[Profit Margin %]`.
5. **Geographic Distribution (Bottom Right):**
   - **Visual:** Map or Filled Map.
   - **Location:** `dim_geography[State]`.
   - **Bubble size:** `[Total Sales]`.
   - **Color:** `[Profit Margin %]`.

---

## 6. Aligning with accoTOOL & Enterprise BIPA Principles

- **Single Slicer Scenario Comparison:** Rather than maintaining 3 disconnected forecast files, scenarios live in the same fact table differentiated by the `Scenario` tag.
- **Accuracy Tracking:** Comparing actual sales against the recorded snapshot of previous forecasts yields a continuous MAPE audit trail.
- **SQL Writeback Synergy:** When operational planners adjust forecasts, updates flow back directly to the SQLite `fact_forecasts` table, ensuring numbers remain synced across teams.
