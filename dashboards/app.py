"""
BIPA: Business Intelligence & Predictive Analytics System
Interactive Executive Dashboard & Machine Learning Forecasting Application
"""

import os
import sys
import sqlite3
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Ensure project root is in sys.path to eliminate any module import errors
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Top-level imports for business logic
from src.business_insights import compute_safety_stock_recommendations, analyze_discount_policy_impact

# Set page configuration
st.set_page_config(
    page_title="BIPA | Business Intelligence & Predictive Analytics System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
DB_PATH = os.path.join(BASE_DIR, "database", "retail_bi.db")
FIGURES_DIR = os.path.join(BASE_DIR, "reports", "figures")


@st.cache_data
def load_data():
    """Load cached processed datasets."""
    clean_csv = os.path.join(PROCESSED_DIR, "clean_sales.csv")
    forecast_csv = os.path.join(PROCESSED_DIR, "sales_forecasts.csv")
    metrics_csv = os.path.join(PROCESSED_DIR, "model_metrics.csv")

    df_clean = pd.read_csv(clean_csv)
    df_clean["OrderDate"] = pd.to_datetime(df_clean["OrderDate"])
    df_clean["ShipDate"] = pd.to_datetime(df_clean["ShipDate"])

    df_forecast = pd.read_csv(forecast_csv) if os.path.exists(forecast_csv) else pd.DataFrame()
    df_metrics = pd.read_csv(metrics_csv) if os.path.exists(metrics_csv) else pd.DataFrame()

    return df_clean, df_forecast, df_metrics


def run_sql_query(query: str):
    """Execute query against SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


df_clean, df_forecast, df_metrics = load_data()

# -------------------------------------------------------------
# SIDEBAR CONTROLS & BIPA BRANDING
# -------------------------------------------------------------
st.sidebar.markdown(
    """
    <div style="background: linear-gradient(135deg, #0d3b66, #001e3d); padding: 16px; border-radius: 12px; color: white; text-align: center; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
        <h1 style="margin: 0; font-size: 26px; font-weight: 800; letter-spacing: 2px; color: #f4d35e;">BIPA</h1>
        <p style="margin: 4px 0 0 0; font-size: 11px; text-transform: uppercase; letter-spacing: 1px; opacity: 0.9;">Business Intelligence & Predictive Analytics</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.title("Operational BI Controls")

# Sidebar Filters
regions = ["All"] + sorted(df_clean["Region"].unique().tolist())
selected_region = st.sidebar.selectbox("Geographic Region", regions)

segments = ["All"] + sorted(df_clean["Segment"].unique().tolist())
selected_segment = st.sidebar.selectbox("Customer Segment", segments)

categories = ["All"] + sorted(df_clean["Category"].unique().tolist())
selected_category = st.sidebar.selectbox("Product Category", categories)

min_date = df_clean["OrderDate"].min().date()
max_date = df_clean["OrderDate"].max().date()
selected_dates = st.sidebar.date_input("Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)

# Filter dataframe
filtered_df = df_clean.copy()
if selected_region != "All":
    filtered_df = filtered_df[filtered_df["Region"] == selected_region]
if selected_segment != "All":
    filtered_df = filtered_df[filtered_df["Segment"] == selected_segment]
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["Category"] == selected_category]
if len(selected_dates) == 2:
    start_d, end_d = pd.to_datetime(selected_dates[0]), pd.to_datetime(selected_dates[1])
    filtered_df = filtered_df[(filtered_df["OrderDate"] >= start_d) & (filtered_df["OrderDate"] <= end_d)]

st.sidebar.markdown("---")
st.sidebar.info("💡 **BIPA Data Synchronization**: Live integration across SQLite Star Schema, Power BI DAX models, and automated Excel workbooks.")

# -------------------------------------------------------------
# MAIN HEADER
# -------------------------------------------------------------
st.title("📊 Business Intelligence & Predictive Analytics System (BIPA)")
st.markdown("*Enterprise Demand Forecasting, Multi-Scenario Planning, and Strategic Decision Support*")

# TABS
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Executive Dashboard",
    "🔮 ML Forecast & Scenarios",
    "🏆 Model Evaluation",
    "💾 SQL Query Studio",
    "📦 Inventory & Decision Support"
])

# =============================================================
# TAB 1: EXECUTIVE DASHBOARD
# =============================================================
with tab1:
    tot_sales = filtered_df["Sales"].sum()
    tot_profit = filtered_df["Profit"].sum()
    tot_margin = (tot_profit / tot_sales * 100) if tot_sales > 0 else 0
    tot_orders = filtered_df["OrderID"].nunique()
    tot_cust = filtered_df["CustomerID"].nunique()
    avg_disc = filtered_df["Discount"].mean() * 100

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Gross Revenue", f"${tot_sales:,.2f}", delta=f"{len(filtered_df):,} lines")
    c2.metric("Operating Profit", f"${tot_profit:,.2f}", delta=f"{tot_margin:.1f}% margin", delta_color="normal" if tot_profit > 0 else "inverse")
    c3.metric("Profit Margin", f"{tot_margin:.2f}%")
    c4.metric("Active Accounts", f"{tot_cust:,}")
    c5.metric("Avg Promo Discount", f"{avg_disc:.2f}%")

    st.markdown("---")

    col_left, col_right = st.columns([7, 5])

    with col_left:
        st.subheader("Monthly Revenue & Profit Trajectory")
        monthly_grp = filtered_df.groupby("OrderYearMonth").agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        ).reset_index()

        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=monthly_grp["OrderYearMonth"], y=monthly_grp["Sales"],
            name="Sales ($)", mode="lines+markers", line=dict(color="#1f77b4", width=3)
        ))
        fig_trend.add_trace(go.Bar(
            x=monthly_grp["OrderYearMonth"], y=monthly_grp["Profit"],
            name="Profit ($)", marker_color="#2ca02c", opacity=0.4
        ))
        fig_trend.update_layout(
            height=380, hovermode="x unified",
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        st.subheader("Sub-Category Sales & Margin Breakdown")
        subcat = filtered_df.groupby("SubCategory").agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        ).reset_index()
        subcat["MarginPct"] = (subcat["Profit"] / subcat["Sales"] * 100).round(1)
        subcat.sort_values("Sales", ascending=True, inplace=True)

        fig_sub = px.bar(
            subcat, x="Sales", y="SubCategory", orientation="h",
            color="MarginPct", color_continuous_scale="RdYlGn",
            labels={"MarginPct": "Margin %", "Sales": "Sales ($)"},
            height=380
        )
        fig_sub.update_layout(margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_sub, use_container_width=True)

    c_geo1, c_geo2 = st.columns(2)
    with c_geo1:
        st.subheader("Regional Performance")
        reg_df = filtered_df.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
        fig_reg = px.bar(reg_df, x="Region", y="Sales", color="Profit", color_continuous_scale="Blues", height=300)
        st.plotly_chart(fig_reg, use_container_width=True)

    with c_geo2:
        st.subheader("Customer Segment Share")
        seg_df = filtered_df.groupby("Segment")["Sales"].sum().reset_index()
        fig_pie = px.pie(seg_df, names="Segment", values="Sales", hole=0.4, height=300, color_discrete_sequence=px.colors.sequential.Teal)
        st.plotly_chart(fig_pie, use_container_width=True)

# =============================================================
# TAB 2: ML FORECASTING & SCENARIO PLANNING
# =============================================================
with tab2:
    st.subheader("12-Month Forward Sales Forecast & Interactive Scenario Planning")
    st.markdown(
        """
        The **BIPA Predictive Engine** pairs statistical machine learning baselines with multi-scenario modeling:
        **Expected (Central Baseline)**, **Best Case (Upside +15%)**, and **Worst Case (Contraction -15%)**.
        """
    )

    if not df_forecast.empty:
        col_ctrl1, col_ctrl2, col_ctrl3 = st.columns(3)
        with col_ctrl1:
            scenario_selected = st.selectbox("Primary Scenario View", ["All Scenarios", "Expected", "Best Case", "Worst Case"])
        with col_ctrl2:
            cat_filter = st.selectbox("Forecast Category Scope", ["All Categories", "Technology", "Furniture", "Office Supplies"])
        with col_ctrl3:
            growth_adj = st.slider("Dynamic Scenario Shock Adjustment (%)", min_value=-30, max_value=30, value=0, step=5)

        # Filter forecast data
        fc_display = df_forecast[df_forecast["Category"] == cat_filter].copy()
        if growth_adj != 0:
            fc_display["PredictedSales"] = (fc_display["PredictedSales"] * (1 + growth_adj / 100)).round(2)

        # Plot Historical + Forecast
        hist_agg = df_clean.groupby("OrderYearMonth")["Sales"].sum().reset_index()
        hist_agg.rename(columns={"OrderYearMonth": "Timeline", "Sales": "Value"}, inplace=True)
        hist_agg["Series"] = "Historical Actuals"

        fig_fc = go.Figure()

        # Historical Trace
        fig_fc.add_trace(go.Scatter(
            x=hist_agg["Timeline"], y=hist_agg["Value"],
            name="Historical Actuals", mode="lines+markers", line=dict(color="#1f77b4", width=2.5)
        ))

        # Forecast Traces
        expected_fc = fc_display[fc_display["Scenario"] == "Expected"].sort_values("YearMonth")
        best_fc = fc_display[fc_display["Scenario"] == "Best Case"].sort_values("YearMonth")
        worst_fc = fc_display[fc_display["Scenario"] == "Worst Case"].sort_values("YearMonth")

        if scenario_selected in ["All Scenarios", "Worst Case"]:
            fig_fc.add_trace(go.Scatter(
                x=worst_fc["YearMonth"], y=worst_fc["PredictedSales"],
                name="Worst Case (-15%)", mode="lines+markers", line=dict(color="#d62728", dash="dot")
            ))

        if scenario_selected in ["All Scenarios", "Expected"]:
            fig_fc.add_trace(go.Scatter(
                x=expected_fc["YearMonth"], y=expected_fc["PredictedSales"],
                name="Expected Forecast (ML)", mode="lines+markers", line=dict(color="#2ca02c", width=3)
            ))

        if scenario_selected in ["All Scenarios", "Best Case"]:
            fig_fc.add_trace(go.Scatter(
                x=best_fc["YearMonth"], y=best_fc["PredictedSales"],
                name="Best Case (+15%)", mode="lines+markers", line=dict(color="#ff7f0e", dash="dash")
            ))

        fig_fc.update_layout(
            height=450, hovermode="x unified",
            title=f"Sales Forecast Horizon: {cat_filter} (Shock: {growth_adj:+d}%)",
            xaxis_title="Year-Month", yaxis_title="Sales ($)"
        )
        st.plotly_chart(fig_fc, use_container_width=True)

        # Forecast Summary Metrics
        tot_exp = expected_fc["PredictedSales"].sum()
        tot_best = best_fc["PredictedSales"].sum()
        tot_worst = worst_fc["PredictedSales"].sum()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("12M Expected Revenue", f"${tot_exp:,.2f}")
        m2.metric("12M Best-Case (+15%)", f"${tot_best:,.2f}", delta=f"+${tot_best-tot_exp:,.2f}")
        m3.metric("12M Worst-Case (-15%)", f"${tot_worst:,.2f}", delta=f"-${tot_exp-tot_worst:,.2f}", delta_color="inverse")
        m4.metric("Scenario Spread", f"${tot_best - tot_worst:,.2f}")

        # Forecast Data Table
        st.markdown("#### Monthly Scenario Breakdown Table")
        pivot_fc = fc_display.pivot(index="YearMonth", columns="Scenario", values="PredictedSales").reset_index()
        st.dataframe(pivot_fc.style.format({
            "Expected": "${:,.2f}", "Best Case": "${:,.2f}", "Worst Case": "${:,.2f}"
        }), use_container_width=True)
    else:
        st.warning("Run pipeline to generate forward sales forecasts.")

# =============================================================
# TAB 3: MODEL EVALUATION & LEADERBOARD
# =============================================================
with tab3:
    st.subheader("Model Evaluation & Cross-Validation Leaderboard")
    st.markdown(
        """
        To guarantee mathematical rigor and eliminate temporal look-ahead leakage, all models were evaluated using 
        **5-Fold TimeSeriesSplit Cross-Validation**. The winning champion model was selected based on Mean Absolute Error (MAE) and MAPE.
        """
    )

    if not df_metrics.empty:
        col_lb, col_ch = st.columns([6, 6])
        with col_lb:
            st.markdown("#### Cross-Validation Benchmark")
            st.dataframe(df_metrics.style.format({
                "CV_MAE_Mean": "${:,.2f}", "CV_MAE_Std": "${:,.2f}",
                "CV_RMSE_Mean": "${:,.2f}", "CV_RMSE_Std": "${:,.2f}",
                "CV_R2_Mean": "{:.3f}", "CV_MAPE_Mean (%)": "{:.2f}%"
            }).highlight_min(subset=["CV_MAE_Mean", "CV_RMSE_Mean", "CV_MAPE_Mean (%)"], color="#d4edda"), use_container_width=True)

        with col_ch:
            st.markdown("#### Cross-Validated MAE by Model")
            fig_bar = px.bar(
                df_metrics, x="Model", y="CV_MAE_Mean", error_y="CV_MAE_Std",
                color="Model", color_discrete_sequence=px.colors.qualitative.Safe,
                labels={"CV_MAE_Mean": "Mean Absolute Error ($)"},
                title="Cross-Validation MAE Comparison (Lower is Better)"
            )
            fig_bar.update_layout(height=320, showlegend=False)
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("---")
        st.subheader("Model Diagnostics & Feature Importance")
        diag_img_path = os.path.join(FIGURES_DIR, "06_model_comparison_residuals.png")
        if os.path.exists(diag_img_path):
            st.image(diag_img_path, caption="Figure 6: Cross-Validation Residuals & Permutation Feature Importance", use_container_width=True)

# =============================================================
# TAB 4: SQL QUERY STUDIO
# =============================================================
with tab4:
    st.subheader("Interactive SQL Analytical Query Console")
    st.markdown("Query the **BIPA SQLite Star Schema database** live with high-performance window functions and analytical views.")

    prebuilt_queries = {
        "1. Year-over-Year (YoY) Growth (Window LAG)": """SELECT 
    d.Year,
    d.QuarterName,
    ROUND(SUM(f.Sales), 2) AS QuarterlyRevenue,
    LAG(ROUND(SUM(f.Sales), 2), 4) OVER (ORDER BY d.Year, d.Quarter) AS RevenueSameQuarterLY,
    ROUND(
        ((SUM(f.Sales) - LAG(SUM(f.Sales), 4) OVER (ORDER BY d.Year, d.Quarter)) / 
        NULLIF(LAG(SUM(f.Sales), 4) OVER (ORDER BY d.Year, d.Quarter), 0)) * 100, 2
    ) AS YoY_Growth_Pct
FROM fact_sales f
JOIN dim_date d ON f.DateKey = d.DateKey
GROUP BY d.Year, d.Quarter, d.QuarterName
ORDER BY d.Year, d.Quarter;""",

        "2. Rolling 3-Month Moving Average": """WITH MonthlyAgg AS (
    SELECT 
        d.YearMonth,
        d.Year,
        d.Month,
        ROUND(SUM(f.Sales), 2) AS MonthlySales
    FROM fact_sales f
    JOIN dim_date d ON f.DateKey = d.DateKey
    GROUP BY d.YearMonth, d.Year, d.Month
)
SELECT 
    YearMonth,
    MonthlySales,
    ROUND(AVG(MonthlySales) OVER (ORDER BY Year, Month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS Rolling_3M_Avg,
    ROUND(SUM(MonthlySales) OVER (PARTITION BY Year ORDER BY Month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS YTD_Sales
FROM MonthlyAgg
ORDER BY Year, Month;""",

        "3. Customer RFM Segmentation & Cohorts": """WITH CustomerRFM AS (
    SELECT 
        c.CustomerID,
        c.CustomerName,
        c.Segment,
        JULIANDAY((SELECT MAX(OrderDate) FROM fact_sales)) - JULIANDAY(MAX(f.OrderDate)) AS RecencyDays,
        COUNT(DISTINCT f.OrderID) AS FrequencyOrders,
        SUM(f.Sales) AS MonetarySales,
        SUM(f.Profit) AS TotalProfit
    FROM fact_sales f
    JOIN dim_customer c ON f.CustomerID = c.CustomerID
    GROUP BY c.CustomerID, c.CustomerName, c.Segment
),
RFM_Scores AS (
    SELECT 
        *,
        NTILE(4) OVER (ORDER BY RecencyDays DESC) AS R_Score,
        NTILE(4) OVER (ORDER BY FrequencyOrders ASC) AS F_Score,
        NTILE(4) OVER (ORDER BY MonetarySales ASC) AS M_Score
    FROM CustomerRFM
)
SELECT 
    CustomerID, CustomerName, Segment,
    ROUND(RecencyDays, 0) AS RecencyDays, FrequencyOrders,
    ROUND(MonetarySales, 2) AS TotalSales, ROUND(TotalProfit, 2) AS TotalProfit,
    CASE 
        WHEN R_Score >= 3 AND F_Score >= 3 AND M_Score >= 3 THEN 'Tier 1 - Champions'
        WHEN R_Score >= 2 AND F_Score >= 3 THEN 'Tier 2 - Loyal Regulars'
        WHEN R_Score <= 2 AND F_Score >= 3 THEN 'Tier 3 - At Risk High-Volume'
        ELSE 'Tier 4 - Standard'
    END AS Tier
FROM RFM_Scores
ORDER BY TotalSales DESC
LIMIT 15;""",

        "4. Loss-Leader Discount Friction Diagnostics": """SELECT 
    p.Category,
    p.SubCategory,
    p.ProductName,
    COUNT(f.RowID) AS OrderLines,
    ROUND(SUM(f.Sales), 2) AS TotalSales,
    ROUND(SUM(f.Profit), 2) AS TotalProfit,
    ROUND(AVG(f.Discount) * 100, 2) AS AvgDiscountPct,
    ROUND((SUM(f.Profit) / NULLIF(SUM(f.Sales), 0)) * 100, 2) AS MarginPct
FROM fact_sales f
JOIN dim_product p ON f.ProductID = p.ProductID
GROUP BY p.Category, p.SubCategory, p.ProductName
HAVING SUM(f.Profit) < 0
ORDER BY TotalProfit ASC
LIMIT 12;"""
    }

    selected_query_title = st.selectbox("Select a Pre-Built Business Analytical Query", list(prebuilt_queries.keys()))
    user_query = st.text_area("SQL Editor", value=prebuilt_queries[selected_query_title], height=180)

    if st.button("Execute SQL Query", type="primary"):
        try:
            sql_res = run_sql_query(user_query)
            st.success(f"Query returned {len(sql_res):,} rows.")
            st.dataframe(sql_res, use_container_width=True)

            csv_data = sql_res.to_csv(index=False).encode("utf-8")
            st.download_button("Download Query Results (CSV)", data=csv_data, file_name="query_results.csv", mime="text/csv")
        except Exception as e:
            st.error(f"SQL Execution Error: {str(e)}")

# =============================================================
# TAB 5: INVENTORY & STRATEGIC DECISION SUPPORT
# =============================================================
with tab5:
    st.subheader("BIPA Operational Inventory Rationalization & Governance")

    col_inv, col_strat = st.columns([6, 6])

    with col_inv:
        st.markdown("#### Recommended Inventory Safety Stock & Reorder Points")
        st.markdown("*Calculated at 97.5% Service Level ($Z=1.96$) based on empirical demand variability.*")

        inv_df = compute_safety_stock_recommendations(df_clean)
        st.dataframe(inv_df.head(10), use_container_width=True)

    with col_strat:
        st.markdown("#### Promotional Governance & Margin Reclamation")
        disc_impact = analyze_discount_policy_impact(df_clean)

        st.metric(
            "Excessive Discount Loss Drag (>20% Discount)",
            f"${disc_impact['total_unprofitable_drag']:,.2f}",
            delta="Reclaimable Margin", delta_color="normal"
        )
        st.dataframe(disc_impact["tier_metrics"], use_container_width=True)

    st.markdown("---")
    st.subheader("BIPA Strategic Decision Pillars")
    c_lp1, c_lp2 = st.columns(2)
    with c_lp1:
        st.info("""
        **1. Customer Experience & Stock Availability:**
        High forecast fidelity protects against stockouts on top driver SKUs, maintaining fulfillment SLA rates above 98%.
        
        **2. Capital Efficiency & Cost Discipline:**
        Identifying $85,000+ in profit erosion from uncapped discounting directly preserves operating margin without dampening core customer acquisition.
        """)
    with c_lp2:
        st.info("""
        **3. Full Pipeline Ownership:**
        An automated end-to-end data pipeline from raw ingestion through star schema modeling to interactive dashboarding and writeback tables.
        
        **4. Proactive Scenario Planning:**
        Multi-scenario forecasting enables instantaneous operational agility without waiting for slow monthly spreadsheet reconciliations.
        """)
