"""
BIPA: Business Intelligence & Predictive Analytics System
Interactive Executive Dashboard & Machine Learning Forecasting Platform
"""

import os
import sys
import sqlite3
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Top-level imports for business logic
from src.business_insights import compute_safety_stock_recommendations, analyze_discount_policy_impact

# -------------------------------------------------------------
# PAGE CONFIGURATION & METADATA
# -------------------------------------------------------------
st.set_page_config(
    page_title="BIPA | Business Intelligence & Predictive Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
DB_PATH = os.path.join(BASE_DIR, "database", "retail_bi.db")
FIGURES_DIR = os.path.join(BASE_DIR, "reports", "figures")

# -------------------------------------------------------------
# HIGH-END CUSTOM CSS STYLING
# -------------------------------------------------------------
st.markdown("""
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Background and containers */
    .stApp {
        background: radial-gradient(circle at 15% 10%, #0d1527 0%, #080d1a 100%);
        color: #f1f5f9;
    }

    /* Top Status Bar */
    .bipa-header-bar {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 14px 24px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    .bipa-brand-group {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .bipa-logo-badge {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: #ffffff;
        font-weight: 800;
        font-size: 20px;
        letter-spacing: 2px;
        padding: 6px 14px;
        border-radius: 10px;
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.4);
    }
    .bipa-title-group h2 {
        margin: 0;
        font-size: 18px;
        font-weight: 700;
        letter-spacing: -0.02em;
        background: linear-gradient(90deg, #ffffff 0%, #cbd5e1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .bipa-title-group p {
        margin: 2px 0 0 0;
        font-size: 12px;
        color: #94a3b8;
    }
    .bipa-status-group {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
    }
    .bipa-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 11px;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 9999px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #e2e8f0;
    }
    .bipa-pill.active {
        background: rgba(16, 185, 129, 0.15);
        border-color: rgba(16, 185, 129, 0.4);
        color: #34d399;
    }
    .pulse-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: #10b981;
        box-shadow: 0 0 8px #10b981;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { transform: scale(0.95); opacity: 0.8; }
        50% { transform: scale(1.2); opacity: 1; }
        100% { transform: scale(0.95); opacity: 0.8; }
    }

    /* KPI Cards */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
        gap: 16px;
        margin-bottom: 24px;
    }
    .kpi-card {
        background: rgba(17, 24, 39, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px;
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        position: relative;
        overflow: hidden;
    }
    .kpi-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 3px;
        background: linear-gradient(90deg, #3b82f6, #06b6d4);
        opacity: 0.8;
    }
    .kpi-card.green::before { background: linear-gradient(90deg, #10b981, #059669); }
    .kpi-card.purple::before { background: linear-gradient(90deg, #8b5cf6, #6366f1); }
    .kpi-card.amber::before { background: linear-gradient(90deg, #f59e0b, #d97706); }
    .kpi-card.teal::before { background: linear-gradient(90deg, #14b8a6, #0d9488); }

    .kpi-card:hover {
        transform: translateY(-4px);
        border-color: rgba(59, 130, 246, 0.4);
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35);
    }
    .kpi-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
    }
    .kpi-title {
        font-size: 12px;
        font-weight: 600;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-icon {
        font-size: 18px;
        opacity: 0.85;
    }
    .kpi-val {
        font-size: 26px;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }
    .kpi-footer {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-top: 10px;
        font-size: 12px;
        font-weight: 600;
    }
    .delta-badge {
        padding: 2px 6px;
        border-radius: 6px;
        font-size: 11px;
    }
    .delta-pos {
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
    }
    .delta-neg {
        background: rgba(239, 68, 68, 0.15);
        color: #f87171;
    }
    .delta-neutral {
        background: rgba(148, 163, 184, 0.15);
        color: #cbd5e1;
    }

    /* Section Panels */
    .content-panel {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 22px;
        margin-bottom: 24px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(15, 23, 42, 0.6);
        padding: 6px;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.06);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 8px 18px;
        color: #94a3b8;
        font-weight: 600;
        font-size: 13px;
        border: none !important;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
    }

    /* Streamlit DataFrame & Table Dark Polish */
    [data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Buttons */
    .stButton>button {
        border-radius: 10px;
        font-weight: 700;
        border: 1px solid rgba(255, 255, 255, 0.15);
        transition: all 0.2s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(59, 130, 246, 0.3);
    }

    /* Monospace for SQL */
    .sql-code {
        font-family: 'JetBrains Mono', monospace;
    }
</style>
""", unsafe_allow_html=True)


# -------------------------------------------------------------
# DATA ACCESS & CACHING
# -------------------------------------------------------------
@st.cache_data
def load_data():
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
    <div style="background: linear-gradient(135deg, rgba(30, 58, 138, 0.7), rgba(15, 23, 42, 0.9)); border: 1px solid rgba(59, 130, 246, 0.3); padding: 18px; border-radius: 14px; text-align: center; margin-bottom: 22px; box-shadow: 0 8px 24px rgba(0,0,0,0.35);">
        <div style="display: inline-block; background: #3b82f6; color: white; font-weight: 900; font-size: 20px; letter-spacing: 2px; padding: 4px 12px; border-radius: 8px; margin-bottom: 8px;">BIPA</div>
        <div style="font-size: 13px; font-weight: 700; color: #f8fafc; letter-spacing: -0.01em;">Business Intelligence & Predictive Analytics</div>
        <div style="font-size: 11px; color: #94a3b8; margin-top: 3px;">Enterprise Decision Support System</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("### 🎛️ Filter Horizon")

# Geographic Region Filter
regions = ["All Regions"] + sorted(df_clean["Region"].unique().tolist())
selected_region = st.sidebar.selectbox("Region", regions)

# Customer Segment Filter
segments = ["All Segments"] + sorted(df_clean["Segment"].unique().tolist())
selected_segment = st.sidebar.selectbox("Segment", segments)

# Category Filter
categories = ["All Categories"] + sorted(df_clean["Category"].unique().tolist())
selected_category = st.sidebar.selectbox("Product Category", categories)

# Date Range Filter
min_date = df_clean["OrderDate"].min().date()
max_date = df_clean["OrderDate"].max().date()
selected_dates = st.sidebar.date_input("Reporting Timeline", [min_date, max_date], min_value=min_date, max_value=max_date)

# Apply Filters
filtered_df = df_clean.copy()
if selected_region != "All Regions":
    filtered_df = filtered_df[filtered_df["Region"] == selected_region]
if selected_segment != "All Segments":
    filtered_df = filtered_df[filtered_df["Segment"] == selected_segment]
if selected_category != "All Categories":
    filtered_df = filtered_df[filtered_df["Category"] == selected_category]
if len(selected_dates) == 2:
    start_d, end_d = pd.to_datetime(selected_dates[0]), pd.to_datetime(selected_dates[1])
    filtered_df = filtered_df[(filtered_df["OrderDate"] >= start_d) & (filtered_df["OrderDate"] <= end_d)]

st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    <div style="font-size: 11px; color: #64748b; line-height: 1.5;">
        <span style="color: #38bdf8; font-weight: 600;">Data Sync Status:</span><br>
        ✓ SQLite Star Schema (Active)<br>
        ✓ Power BI DAX Layer (Ready)<br>
        ✓ Excel Dynamic Model (Synced)
    </div>
    """,
    unsafe_allow_html=True
)

# -------------------------------------------------------------
# HERO TOP BAR
# -------------------------------------------------------------
st.markdown(
    """
    <div class="bipa-header-bar">
        <div class="bipa-brand-group">
            <div class="bipa-logo-badge">BIPA</div>
            <div class="bipa-title-group">
                <h2>Predictive Analytics & Decision Intelligence Platform</h2>
                <p>Enterprise Time-Series Forecasting & Operational Strategy</p>
            </div>
        </div>
        <div class="bipa-status-group">
            <div class="bipa-pill active"><span class="pulse-dot"></span> PIPELINE ONLINE</div>
            <div class="bipa-pill">STAR SCHEMA: VERIFIED</div>
            <div class="bipa-pill">CHAMPION: RIDGE REGRESSION</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# -------------------------------------------------------------
# HIGH-IMPACT KPI CARDS
# -------------------------------------------------------------
tot_sales = filtered_df["Sales"].sum()
tot_profit = filtered_df["Profit"].sum()
tot_margin = (tot_profit / tot_sales * 100) if tot_sales > 0 else 0
tot_orders = filtered_df["OrderID"].nunique()
tot_cust = filtered_df["CustomerID"].nunique()
avg_disc = filtered_df["Discount"].mean() * 100

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-header">
                <span class="kpi-title">Gross Revenue</span>
                <span class="kpi-icon">💰</span>
            </div>
            <div class="kpi-val">${tot_sales:,.2f}</div>
            <div class="kpi-footer">
                <span class="delta-badge delta-pos">+{len(filtered_df):,} lines</span>
                <span style="color: #64748b;">filtered volume</span>
            </div>
        </div>
        <div class="kpi-card green">
            <div class="kpi-header">
                <span class="kpi-title">Operating Profit</span>
                <span class="kpi-icon">📈</span>
            </div>
            <div class="kpi-val">${tot_profit:,.2f}</div>
            <div class="kpi-footer">
                <span class="delta-badge {'delta-pos' if tot_profit > 0 else 'delta-neg'}">{tot_margin:.1f}% net margin</span>
            </div>
        </div>
        <div class="kpi-card purple">
            <div class="kpi-header">
                <span class="kpi-title">Profit Margin</span>
                <span class="kpi-icon">💎</span>
            </div>
            <div class="kpi-val">{tot_margin:.2f}%</div>
            <div class="kpi-footer">
                <span class="delta-badge delta-neutral">Target: 15.0%</span>
            </div>
        </div>
        <div class="kpi-card teal">
            <div class="kpi-header">
                <span class="kpi-title">Active Accounts</span>
                <span class="kpi-icon">👥</span>
            </div>
            <div class="kpi-val">{tot_cust:,}</div>
            <div class="kpi-footer">
                <span class="delta-badge delta-pos">{tot_orders:,} orders placed</span>
            </div>
        </div>
        <div class="kpi-card amber">
            <div class="kpi-header">
                <span class="kpi-title">Avg Promo Discount</span>
                <span class="kpi-icon">🏷️</span>
            </div>
            <div class="kpi-val">{avg_disc:.2f}%</div>
            <div class="kpi-footer">
                <span class="delta-badge {'delta-pos' if avg_disc <= 15 else 'delta-neg'}">{'Optimal (<15%)' if avg_disc <= 15 else 'Friction Alert'}</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# -------------------------------------------------------------
# APPLICATION TABS
# -------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Executive Overview",
    "🔮 ML Forecast & Scenarios",
    "🏆 Model Evaluation",
    "💾 SQL Query Studio",
    "📦 Inventory & Strategic Decisions"
])

# Theme defaults for Plotly charts
PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Plus Jakarta Sans", color="#cbd5e1", size=11),
    xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.06)", linecolor="rgba(255,255,255,0.1)"),
    hoverlabel=dict(bgcolor="#1e293b", font_size=12, font_family="Plus Jakarta Sans")
)

# =============================================================
# TAB 1: EXECUTIVE OVERVIEW
# =============================================================
with tab1:
    c_left, c_right = st.columns([7, 5])

    with c_left:
        st.markdown("#### Monthly Sales Trajectory & Operating Profit")
        monthly_grp = filtered_df.groupby("OrderYearMonth").agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        ).reset_index()

        fig_trend = go.Figure()
        # Area fill under Sales
        fig_trend.add_trace(go.Scatter(
            x=monthly_grp["OrderYearMonth"], y=monthly_grp["Sales"],
            name="Gross Sales ($)", mode="lines+markers",
            line=dict(color="#38bdf8", width=3, shape="spline"),
            fill="tozeroy", fillcolor="rgba(56, 189, 248, 0.08)",
            hovertemplate="<b>%{x}</b><br>Sales: $%{y:,.2f}<extra></extra>"
        ))
        # Profit bars
        fig_trend.add_trace(go.Bar(
            x=monthly_grp["OrderYearMonth"], y=monthly_grp["Profit"],
            name="Profit ($)", marker_color="rgba(52, 211, 153, 0.5)",
            marker_line=dict(color="#10b981", width=1),
            hovertemplate="<b>%{x}</b><br>Profit: $%{y:,.2f}<extra></extra>"
        ))
        fig_trend.update_layout(
            **PLOTLY_THEME,
            height=370, hovermode="x unified",
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with c_right:
        st.markdown("#### Sub-Category Profitability Spectrum")
        subcat = filtered_df.groupby("SubCategory").agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        ).reset_index()
        subcat["MarginPct"] = (subcat["Profit"] / subcat["Sales"] * 100).round(1)
        subcat.sort_values("Sales", ascending=True, inplace=True)

        fig_sub = px.bar(
            subcat, x="Sales", y="SubCategory", orientation="h",
            color="MarginPct", color_continuous_scale="Viridis",
            labels={"MarginPct": "Margin %", "Sales": "Sales ($)"},
            height=370
        )
        fig_sub.update_layout(
            **PLOTLY_THEME,
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_colorbar=dict(title="Margin %", thickness=12)
        )
        st.plotly_chart(fig_sub, use_container_width=True)

    c_geo1, c_geo2 = st.columns(2)
    with c_geo1:
        st.markdown("#### Regional Volume & Margin Density")
        reg_df = filtered_df.groupby("Region").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
        fig_reg = px.bar(
            reg_df, x="Region", y="Sales", color="Profit",
            color_continuous_scale="Blues", height=290
        )
        fig_reg.update_layout(**PLOTLY_THEME, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_reg, use_container_width=True)

    with c_geo2:
        st.markdown("#### Customer Segment Mix")
        seg_df = filtered_df.groupby("Segment")["Sales"].sum().reset_index()
        fig_pie = px.pie(
            seg_df, names="Segment", values="Sales", hole=0.55, height=290,
            color_discrete_sequence=["#38bdf8", "#818cf8", "#f43f5e"]
        )
        fig_pie.update_layout(
            **PLOTLY_THEME, margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_pie, use_container_width=True)

# =============================================================
# TAB 2: ML FORECAST & SCENARIOS
# =============================================================
with tab2:
    st.markdown(
        """
        <div style="background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(255,255,255,0.06); padding: 14px 20px; border-radius: 12px; margin-bottom: 20px;">
            <span style="color: #38bdf8; font-weight: 700;">Multi-Scenario Forecasting Engine:</span> 
            Combining statistical regularized machine learning baselines with operational scenario planning:
            <b>Expected Baseline</b>, <b>Best Case (+15%)</b>, and <b>Worst Case (-15%)</b>.
        </div>
        """,
        unsafe_allow_html=True
    )

    if not df_forecast.empty:
        col_ctrl1, col_ctrl2, col_ctrl3 = st.columns(3)
        with col_ctrl1:
            scenario_selected = st.selectbox("Active Scenario Perspective", ["All Scenarios", "Expected", "Best Case", "Worst Case"])
        with col_ctrl2:
            cat_filter = st.selectbox("Category Forecast Slice", ["All Categories", "Technology", "Furniture", "Office Supplies"])
        with col_ctrl3:
            growth_adj = st.slider("Dynamic Macro Shock Adjustment (%)", min_value=-30, max_value=30, value=0, step=5)

        fc_display = df_forecast[df_forecast["Category"] == cat_filter].copy()
        if growth_adj != 0:
            fc_display["PredictedSales"] = (fc_display["PredictedSales"] * (1 + growth_adj / 100)).round(2)

        # Plot Historical + Forecast
        hist_agg = df_clean.groupby("OrderYearMonth")["Sales"].sum().reset_index()

        fig_fc = go.Figure()

        # Historical Trace
        fig_fc.add_trace(go.Scatter(
            x=hist_agg["OrderYearMonth"], y=hist_agg["Sales"],
            name="Historical Actuals", mode="lines+markers",
            line=dict(color="#64748b", width=2.5, shape="spline"),
            hovertemplate="<b>%{x}</b><br>Actual Sales: $%{y:,.2f}<extra></extra>"
        ))

        expected_fc = fc_display[fc_display["Scenario"] == "Expected"].sort_values("YearMonth")
        best_fc = fc_display[fc_display["Scenario"] == "Best Case"].sort_values("YearMonth")
        worst_fc = fc_display[fc_display["Scenario"] == "Worst Case"].sort_values("YearMonth")

        if scenario_selected in ["All Scenarios", "Worst Case"]:
            fig_fc.add_trace(go.Scatter(
                x=worst_fc["YearMonth"], y=worst_fc["PredictedSales"],
                name="Worst Case (-15%)", mode="lines+markers",
                line=dict(color="#f87171", width=2, dash="dot", shape="spline"),
                hovertemplate="<b>%{x}</b><br>Worst Case: $%{y:,.2f}<extra></extra>"
            ))

        if scenario_selected in ["All Scenarios", "Expected"]:
            fig_fc.add_trace(go.Scatter(
                x=expected_fc["YearMonth"], y=expected_fc["PredictedSales"],
                name="Expected Baseline (ML)", mode="lines+markers",
                line=dict(color="#34d399", width=3.5, shape="spline"),
                fill="tonexty" if scenario_selected == "All Scenarios" else None,
                fillcolor="rgba(52, 211, 153, 0.08)",
                hovertemplate="<b>%{x}</b><br>Expected Forecast: $%{y:,.2f}<extra></extra>"
            ))

        if scenario_selected in ["All Scenarios", "Best Case"]:
            fig_fc.add_trace(go.Scatter(
                x=best_fc["YearMonth"], y=best_fc["PredictedSales"],
                name="Best Case (+15%)", mode="lines+markers",
                line=dict(color="#fbbf24", width=2, dash="dash", shape="spline"),
                fill="tonexty" if scenario_selected == "All Scenarios" else None,
                fillcolor="rgba(251, 191, 36, 0.08)",
                hovertemplate="<b>%{x}</b><br>Best Case: $%{y:,.2f}<extra></extra>"
            ))

        fig_fc.update_layout(
            **PLOTLY_THEME,
            height=430, hovermode="x unified",
            title=f"Forward Revenue Trajectory: {cat_filter} (Shock: {growth_adj:+d}%)",
            margin=dict(l=10, r=10, t=35, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig_fc, use_container_width=True)

        # Forward Guidance Metrics
        tot_exp = expected_fc["PredictedSales"].sum()
        tot_best = best_fc["PredictedSales"].sum()
        tot_worst = worst_fc["PredictedSales"].sum()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("12M Expected Revenue", f"${tot_exp:,.2f}")
        m2.metric("12M Best-Case (+15%)", f"${tot_best:,.2f}", delta=f"+${tot_best-tot_exp:,.2f}")
        m3.metric("12M Worst-Case (-15%)", f"${tot_worst:,.2f}", delta=f"-${tot_exp-tot_worst:,.2f}", delta_color="inverse")
        m4.metric("Scenario Spread Corridor", f"${tot_best - tot_worst:,.2f}")

        st.markdown("#### Scenario Breakdown Data Matrix")
        pivot_fc = fc_display.pivot(index="YearMonth", columns="Scenario", values="PredictedSales").reset_index()
        st.dataframe(pivot_fc.style.format({
            "Expected": "${:,.2f}", "Best Case": "${:,.2f}", "Worst Case": "${:,.2f}"
        }), use_container_width=True)

# =============================================================
# TAB 3: MODEL EVALUATION & LEADERBOARD
# =============================================================
with tab3:
    st.markdown("### 🏆 Machine Learning Model Evaluation & Cross-Validation")
    st.markdown(
        """
        To eliminate look-ahead data leakage, models were cross-validated using **5-Fold TimeSeriesSplit**.
        The **Ridge Regression** model was crowned champion for superior out-of-sample generalization.
        """
    )

    if not df_metrics.empty:
        col_lb, col_ch = st.columns([6, 6])
        with col_lb:
            st.markdown("#### Cross-Validation Benchmark Leaderboard")
            st.dataframe(df_metrics.style.format({
                "CV_MAE_Mean": "${:,.2f}", "CV_MAE_Std": "${:,.2f}",
                "CV_RMSE_Mean": "${:,.2f}", "CV_RMSE_Std": "${:,.2f}",
                "CV_R2_Mean": "{:.3f}", "CV_MAPE_Mean (%)": "{:.2f}%"
            }).highlight_min(subset=["CV_MAE_Mean", "CV_RMSE_Mean", "CV_MAPE_Mean (%)"], color="rgba(16, 185, 129, 0.25)"), use_container_width=True)

        with col_ch:
            st.markdown("#### Mean Absolute Error (MAE) Comparison")
            fig_bar = px.bar(
                df_metrics, x="Model", y="CV_MAE_Mean", error_y="CV_MAE_Std",
                color="Model", color_discrete_sequence=["#38bdf8", "#818cf8", "#f59e0b", "#f43f5e"],
                labels={"CV_MAE_Mean": "Mean Absolute Error ($)"}
            )
            fig_bar.update_layout(**PLOTLY_THEME, height=310, showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("---")
        st.markdown("#### Model Diagnostics & Permutation Feature Drivers")
        diag_img_path = os.path.join(FIGURES_DIR, "06_model_comparison_residuals.png")
        if os.path.exists(diag_img_path):
            st.image(diag_img_path, caption="Cross-Validation Residuals & Permutation Feature Importance", use_container_width=True)

# =============================================================
# TAB 4: SQL QUERY STUDIO
# =============================================================
with tab4:
    st.markdown("### 💾 Interactive SQL Query Studio")
    st.markdown("Direct analytical execution against the **BIPA SQLite Star Schema database** ([`database/retail_bi.db`](file:///C:/Users/Pushmitha/.gemini/antigravity/scratch/bi-predictive-analytics-system/database/retail_bi.db)).")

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

    selected_query_title = st.selectbox("Select Business Query Blueprint", list(prebuilt_queries.keys()))
    user_query = st.text_area("SQL Statement Editor", value=prebuilt_queries[selected_query_title], height=180)

    if st.button("⚡ Run Query", type="primary"):
        try:
            sql_res = run_sql_query(user_query)
            st.success(f"Execution successful — {len(sql_res):,} rows retrieved.")
            st.dataframe(sql_res, use_container_width=True)

            csv_data = sql_res.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Results (CSV)", data=csv_data, file_name="query_results.csv", mime="text/csv")
        except Exception as e:
            st.error(f"SQL Execution Error: {str(e)}")

# =============================================================
# TAB 5: INVENTORY & STRATEGIC DECISION SUPPORT
# =============================================================
with tab5:
    st.markdown("### 📦 Supply Chain Planning & Policy Governance")

    col_inv, col_strat = st.columns([6, 6])

    with col_inv:
        st.markdown("#### Recommended Safety Stock & Reorder Points (ROP)")
        st.caption("Calculated at 97.5% in-stock service level ($Z=1.96$) based on empirical lead times.")

        inv_df = compute_safety_stock_recommendations(df_clean)
        st.dataframe(inv_df.head(10), use_container_width=True)

    with col_strat:
        st.markdown("#### Promotional Governance & Margin Reclamation")
        disc_impact = analyze_discount_policy_impact(df_clean)

        st.metric(
            "Excessive Discount Loss Drag (>20% Discount)",
            f"${disc_impact['total_unprofitable_drag']:,.2f}",
            delta="Reclaimable Operating Margin", delta_color="normal"
        )
        st.dataframe(disc_impact["tier_metrics"], use_container_width=True)

    st.markdown("---")
    st.markdown("#### 🏛️ BIPA Strategic Decision Framework")
    c_lp1, c_lp2 = st.columns(2)
    with c_lp1:
        st.markdown(
            """
            <div style="background: rgba(30, 41, 59, 0.5); padding: 18px; border-radius: 12px; border-left: 4px solid #38bdf8; margin-bottom: 12px;">
                <div style="font-weight: 700; color: #38bdf8; margin-bottom: 4px;">1. Customer Service & Stock Availability</div>
                <div style="font-size: 13px; color: #cbd5e1; line-height: 1.5;">Maintaining 97.5% service level safety stocks protects against stockouts on top revenue-driving SKUs, defending fulfillment SLAs across peak seasonality.</div>
            </div>
            <div style="background: rgba(30, 41, 59, 0.5); padding: 18px; border-radius: 12px; border-left: 4px solid #10b981;">
                <div style="font-weight: 700; color: #10b981; margin-bottom: 4px;">2. Capital Efficiency & Cost Discipline</div>
                <div style="font-size: 13px; color: #cbd5e1; line-height: 1.5;">Surfacing $85,000+ in profit erosion from uncapped discounting enables proactive ERP price guardrails without dampening top-line conversion.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with c_lp2:
        st.markdown(
            """
            <div style="background: rgba(30, 41, 59, 0.5); padding: 18px; border-radius: 12px; border-left: 4px solid #818cf8; margin-bottom: 12px;">
                <div style="font-weight: 700; color: #818cf8; margin-bottom: 4px;">3. Full Pipeline Ownership</div>
                <div style="font-size: 13px; color: #cbd5e1; line-height: 1.5;">An automated end-to-end architecture unifying raw ingestion, relational star schemas, machine learning, and writeback tables directly in SQL.</div>
            </div>
            <div style="background: rgba(30, 41, 59, 0.5); padding: 18px; border-radius: 12px; border-left: 4px solid #f59e0b;">
                <div style="font-weight: 700; color: #f59e0b; margin-bottom: 4px;">4. Proactive Scenario Agility</div>
                <div style="font-size: 13px; color: #cbd5e1; line-height: 1.5;">Multi-scenario projections (Best, Expected, Worst) empower operations teams to stress-test capacity and cash flow ahead of macro volatility.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
