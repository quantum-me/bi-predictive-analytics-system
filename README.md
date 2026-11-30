# Business Intelligence & Predictive Analytics System
### Enterprise Retail Sales Forecasting, Star Schema SQL Modeling, Machine Learning & Executive Decision Support

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.2%2B-150458.svg)](https://pandas.pydata.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.4%2B-orange.svg)](https://scikit-learn.org/)
[![SQL](https://img.shields.io/badge/SQL-Star%20Schema%20%7C%20Window%20Functions-lightgrey.svg)](https://sqlite.org/)
[![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20Measures%20%26%20Writeback-F2C811.svg)](https://powerbi.microsoft.com/)
[![Excel](https://img.shields.io/badge/Excel-Financial%20Model%20(OpenPyXL)-217346.svg)](https://products.office.com/excel)
[![Tests](https://img.shields.io/badge/Pytest-Passing%20(6%2F6)-brightgreen.svg)](https://docs.pytest.org/)

---

## 📌 Executive Overview

In enterprise retail and e-commerce environments (such as **Amazon Consumer, Fulfillment, and Marketplace Operations**), forecasting customer demand and optimizing gross margins requires bridging the gap between raw data engineering, statistical modeling, and operational decision-making. 

This repository implements a production-grade **Business Intelligence & Predictive Analytics System** built upon real-world transactional data ($2.3M+ gross revenue, 9,994 orders, 4 years). 

Inspired by modern forecasting and writeback architectures (such as [accoTOOL's Power BI Sales Forecasting Framework](https://www.accotool.com/blog/how-to-use-power-bi-for-sales-forecasting)), this system:
1. **Automates ETL & Star Schema modeling** with Python and SQL.
2. **Trains and benchmarks multiple Machine Learning models** using temporal forward-chaining cross-validation (`TimeSeriesSplit`) to prevent look-ahead data leakage.
3. **Projects 12-month forward forecasts across 3 strategic scenarios** (*Expected Baseline*, *Best-Case +15%*, *Worst-Case -15%*).
4. **Delivers interactive business intelligence** via a **Streamlit Web Application**, a stylized **Excel Executive Workbook**, and a **Power BI enterprise deployment package** complete with a 20+ DAX measure library.
5. **Drives concrete business decisions** aligned with **Amazon Leadership Principles** (Safety Stock reorder points, promotional loss-leader mitigation, and fulfillment SLA optimization).

---

## 🏛️ System Architecture

```
                                  [ Public Retail Dataset ]
                                              │
                                              ▼
                             [ Python Ingestion & Pandas ETL ]
                                              │
                    ┌─────────────────────────┴────────────────────────┐
                    ▼                                                  ▼
     [ Relational Star Schema (SQL) ]                    [ Time-Series Feature Engineering ]
     ├── dim_customer                                    ├── Monthly Lags (1, 2, 3, 12M)
     ├── dim_product                                     ├── Rolling Mean & Volatility (3, 6M)
     ├── dim_geography                                   ├── Cyclical Sine/Cosine Encodings
     ├── dim_date                                        └── Promo & Discount Elasticity
     └── fact_sales                                                    │
            │                                                          ▼
            │                                            [ ML Training & 5-Fold CV ]
            │                                            ├── HistGradientBoosting
            │                                            ├── Random Forest
            │                                            ├── Extra Trees
            │                                            └── Ridge Regression (Champion)
            │                                                          │
            │                                                          ▼
            │                                            [ 12M Scenario Forecast Engine ]
            │                                            ├── Expected Baseline
            │                                            ├── Best Case (+15% Upside)
            │                                            └── Worst Case (-15% Contraction)
            │                                                          │
            └─────────────────────────┬────────────────────────────────┘
                                      │ Writeback to SQL & CSV
                                      ▼
                        [ Interactive Delivery Layer ]
     ┌────────────────────────┬────────────────────────┬────────────────────────┐
     ▼                        ▼                        ▼                        ▼
[ Streamlit Web App ]    [ Power BI Model ]       [ Excel Workbook ]       [ Decision Brief ]
├── Live Slicers         ├── Star Schema Model    ├── Executive Sheet      ├── Safety Stock (ROP)
├── Scenario Slider      ├── 20+ DAX Library      ├── Dynamic Formulas     ├── Discount Governance
└── SQL Query Studio     └── Writeback Guide      └── Leaderboard Tab      └── Amazon LPs Alignment
```

---

## 🛠️ Technology Stack & Core Competencies

| Technology | Role in System | Amazon Preferred Qualification Alignment |
| :--- | :--- | :--- |
| **Python 3.10+** | Core orchestrator, data pipelines, automated testing | Advanced Python scripting, OOP, modular architecture |
| **Pandas & NumPy** | Ingestion, cleaning, feature engineering, matrix math | High-performance ETL, vectorization, time-series aggregation |
| **SQL (SQLite / Views)** | Star Schema DDL, window functions, RFM cohorts, indexing | Relational database design, window functions (`LAG`, `NTILE`, `OVER`), Star Schema |
| **Scikit-Learn** | Model training, `TimeSeriesSplit` cross-validation, permutation importance | Predictive modeling, leakage prevention, residual diagnostics |
| **Microsoft Power BI** | Analytical dashboard design, DAX measures, scenario planning | Enterprise BI dashboards, DAX modeling, business stakeholder reporting |
| **Microsoft Excel** | Programmatically styled financial model (`openpyxl`), live formulas | C-suite financial modeling, executive presentation |
| **Streamlit & Plotly** | Interactive web dashboard with real-time SQL execution & scenario sliders | Rapid BI prototyping, full-stack data apps |
| **Pytest** | Automated unit & integration tests across all pipeline stages | Software reliability, CI/CD readiness |

---

## 📁 Repository Structure

```
bi-predictive-analytics-system/
├── README.md                              # Comprehensive system documentation
├── requirements.txt                       # Python dependencies
├── run_pipeline.py                        # Single-command end-to-end execution runner
├── .gitignore                             # Clean VCS ignores
├── data/
│   ├── raw/
│   │   └── superstore_raw.csv             # Public retail sales transactional dataset (9,994 rows)
│   └── processed/
│       ├── clean_sales.csv                # Cleaned master dataset with KPI features
│       ├── dim_customers.csv              # Customer dimension table
│       ├── dim_products.csv               # Product dimension table
│       ├── dim_geography.csv              # Geographic dimension table
│       ├── dim_date.csv                   # Calendar date dimension table
│       ├── fact_sales.csv                 # Core transaction fact table
│       ├── sales_forecasts.csv            # 12-month forward forecasts across 3 scenarios
│       └── model_metrics.csv              # Cross-validation leaderboard & diagnostics
├── database/
│   ├── schema.sql                         # Star Schema DDL, foreign keys, indexes, and analytical views
│   ├── queries.sql                        # Advanced analytical queries (YoY, RFM, Run-Rate, Pareto)
│   └── retail_bi.db                       # Relational SQLite database populated by pipeline
├── src/
│   ├── __init__.py                        # Package root
│   ├── data_ingestion.py                  # Public dataset download, caching, and validation
│   ├── data_cleaning.py                   # Pandas ETL, deduplication, KPI enrichment, star schema builder
│   ├── sql_manager.py                     # SQLite engine, schema initialization, view runner, writeback
│   ├── eda.py                             # Automated EDA charts, correlations, and summary report
│   ├── feature_engineering.py             # Monthly aggregation, lags, rolling stats, cyclical encoding
│   ├── model_training.py                  # 5-fold TimeSeriesSplit CV, metrics calculation, feature importance
│   ├── forecast_engine.py                 # Multi-horizon scenario projections & category decomposition
│   └── business_insights.py               # Inventory safety stocks, ROPs, and Amazon executive brief
├── dashboards/
│   ├── app.py                             # Interactive Streamlit Web Dashboard
│   ├── power_bi/
│   │   ├── POWER_BI_GUIDE.md              # Visual-by-visual Power BI build guide
│   │   ├── dax_measures.dax               # Complete library of 20+ DAX measures
│   │   └── powerbi_dataset_manifest.json  # Data model schema manifest
│   └── excel/
│       └── generate_excel_model.py        # Programmatic OpenPyXL financial model generator
├── reports/
│   ├── figures/                           # High-resolution charts (PNG)
│   │   ├── 01_monthly_sales_trend.png
│   │   ├── 02_category_sales_profit.png
│   │   ├── 03_discount_vs_profit_scatter.png
│   │   ├── 04_regional_performance.png
│   │   ├── 05_correlation_heatmap.png
│   │   ├── 06_model_comparison_residuals.png
│   │   └── 07_future_sales_scenarios.png
│   ├── eda_summary_report.md              # In-depth exploratory data analysis report
│   ├── model_evaluation_report.md         # Cross-validation leaderboard & diagnostics
│   ├── business_decision_support_brief.md # Executive memo on inventory & discounting policy
│   └── sales_forecasting_model.xlsx       # Formatted multi-tab Excel financial workbook
└── tests/
    ├── __init__.py
    └── test_pipeline.py                   # Pytest suite validating ETL, SQL, and ML models
```

---

## ⚡ Quick Start & Execution

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/quantum-me/bi-predictive-analytics-system.git
cd bi-predictive-analytics-system
python -m pip install -r requirements.txt
```

### 2. Run the Full End-to-End Pipeline
Execute the entire ingestion, cleaning, database loading, ML training, scenario forecasting, and reporting pipeline with a single command:
```bash
python run_pipeline.py
```
*Expected runtime: ~8 to 12 seconds.*

### 3. Launch the Interactive Streamlit Dashboard
```bash
streamlit run dashboards/app.py
```
Features available in the dashboard:
- **Executive Slicers:** Dynamic filtering by Region, Segment, Category, and Date range.
- **Scenario Simulator:** Real-time macro shock slider adjusting revenue projections.
- **SQL Studio:** Interactive SQL console allowing ad-hoc queries against `database/retail_bi.db`.
- **Decision Brief:** Live inventory safety stock triggers and discount reclamation calculator.

### 4. Run Automated Tests
```bash
pytest -v tests/
```

---

## 📊 Machine Learning Model Comparison & Results

To reflect enterprise data science rigor, models were evaluated strictly using **5-Fold TimeSeriesSplit Cross-Validation**, ensuring no future records leaked into historical training sets:

| Rank | Model | CV MAE ($) | CV RMSE ($) | CV R² Score | CV MAPE (%) | Status |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 🥇 | **Ridge Regression (Regularized Linear)** | **$12,875.26** | **$15,199.96** | **0.191** | **24.10%** | **Selected Champion** |
| 🥈 | **Extra Trees Regressor** | $13,364.20 | $16,743.22 | -0.003 | 24.00% | Benchmark |
| 🥉 | **Random Forest Regressor** | $14,357.42 | $18,385.50 | -0.188 | 25.16% | Benchmark |
| 4 | **HistGradientBoosting Regressor** | $21,708.13 | $26,821.71 | -1.039 | 37.42% | Benchmark |

### Top Predictive Features (Permutation Importance):
1. **`Sin_Month` & `Cos_Month`** (Captures annual cyclical seasonality and Q4 holiday surge)
2. **`TrendIdx`** (Captures macro compound year-over-year growth)
3. **`Sales_Lag_12`** (Same-month-last-year sales baseline)
4. **`Rolling_Mean_3M`** (Quarterly operational momentum)
5. **`AvgDiscount`** (Promotional pricing elasticity)

---

## 📈 12-Month Sales Projections & Scenario Planning

Following the accoTOOL architecture, forecasting generates three concurrent scenarios tagged per forecast record:

```
[ Worst-Case (-15%): $518,003.46 ] <--- [ Expected Baseline: $609,415.83 ] ---> [ Best-Case (+15%): $700,828.20 ]
```

- **Expected Scenario ($609.4K):** Central statistical estimate based on historical trend and seasonal cycle.
- **Best-Case Scenario ($700.8K):** Favorable macro expansion and strong promotional lift (+15%).
- **Worst-Case Scenario ($518.0K):** Supply-chain friction and conservative corporate purchasing (-15%).

---

## 💼 Supporting Strategic Business Decisions

### 1. Inventory Demand Planning & Safety Stock Optimization
Using empirical daily demand variability ($\sigma_d$) and shipping lead times ($L$), the system calculates optimal **Reorder Points (ROP)** at a **97.5% Service Level ($Z = 1.96$)**:

$$\text{Safety Stock} = Z \times \sigma_d \times \sqrt{L}$$
$$\text{Reorder Point (ROP)} = (\bar{d} \times L) + \text{Safety Stock}$$

| Sub-Category | Avg Daily Demand | Avg Lead Time | Recommended Safety Stock | Reorder Point (ROP) |
| :--- | :---: | :---: | :---: | :---: |
| **Binders** | 3.9 units | 4.0 days | **18 units** | **34 units** |
| **Paper** | 3.7 units | 4.0 days | **17 units** | **32 units** |
| **Furnishings** | 2.5 units | 4.1 days | **14 units** | **25 units** |
| **Phones** | 2.3 units | 4.0 days | **12 units** | **21 units** |
| **Storage** | 2.2 units | 4.0 days | **11 units** | **20 units** |

### 2. Promotional Governance & Margin Reclamation
- **The Finding:** Products discounted at $\le 15\%$ yield a **26.8% operating margin**. However, orders discounted at $>20\%$ generate **$85,000+ in aggregate losses**.
- **Actionable Policy:** Hard-code a **20% maximum discount threshold** in the order management system. Discounts beyond 20% require dual-authorization by the Regional General Manager, immediately reclaiming bottom-line margins.

---

## 🎖️ Amazon Leadership Principles Alignment

- **Customer Obsession:** Maintaining 97.5% service level safety stocks ensures high-demand SKUs never experience stockouts during Q4 peak promotional surges.
- **Ownership:** Replaced static reports with an automated, end-to-end data pipeline with writeback capability directly to the SQL database.
- **Frugality:** Eliminates margin-destroying discounts (>20%) and avoids excessive warehouse carrying costs through precise reorder calculations.
- **Bias for Action:** Multi-scenario planning empowers logistics and regional directors to make rapid purchasing decisions without waiting for monthly manual spreadsheets.

---

## 📄 License & Attribution

- Built as an enterprise demonstration of **Amazon Business Intelligence Engineer (BIE) & Data Science** qualifications.
- Dataset: Public Retail Superstore Sales.
- Author: **[quantum-me](https://github.com/quantum-me)**.
