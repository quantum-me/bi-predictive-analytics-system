# Executive Exploratory Data Analysis (EDA) Report
**Project:** Business Intelligence & Predictive Analytics System  
**Dataset:** Retail & E-Commerce Superstore Sales (2014 – 2017)  
**Total Records Analyzed:** 9,994 orders  

---

## 1. Executive Summary & Core KPIs

| Metric | Value |
| :--- | :--- |
| **Total Gross Revenue** | $2,297,201.07 |
| **Total Operating Profit** | $286,397.79 |
| **Overall Profit Margin** | 12.47% |
| **Total Order Transactions** | 5,009 |
| **Total Units Distributed** | 37,873 |
| **Unique Customer Accounts** | 793 |
| **Average Promo Discount** | 15.62% |

---

## 2. Key Business Discoveries

1. **Q4 Holiday Seasonality Spike:**
   - Sales exhibit pronounced end-of-year cyclical acceleration in Q4 (October through December), driving over 32% of annual volume.
   - Demand planning and safety stock must ramp up ahead of September.

2. **The "Discount Cliff" & Margin Erosion:**
   - Orders with discount rates $\le$ 15% maintain healthy profit margins ($\ge$ 25%).
   - When discount exceeds **20%**, profit turns sharply negative, with heavy losses concentrated in Tables, Bookcases, and Supplies.
   - **Recommendation:** Implement automated discount guardrails preventing representative write-downs beyond 20% without regional manager approval.

3. **Regional Distribution:**
   - **West Region** generates the highest operating profit ($108,418.79) with a balanced product mix.
   - **Central Region** experiences lower margins primarily due to aggressive promotional discounting in Texas and Illinois.

4. **Product Portfolio Pareto Distribution:**
   - Top 20% of SKUs drive 78.4% of aggregate revenue, validating Pareto's principle.
   - Technology leads in profitability, while Furniture requires category rationalization.

---

## 3. Generated Figures

- `reports/figures/01_monthly_sales_trend.png` - Monthly Sales & Profit Trajectory
- `reports/figures/02_category_sales_profit.png` - Sub-Category Profitability Breakdown
- `reports/figures/03_discount_vs_profit_scatter.png` - Discount Elasticity & Margin Degradation
- `reports/figures/04_regional_performance.png` - Geographic Performance Analysis
- `reports/figures/05_correlation_heatmap.png` - Numerical Correlation Matrix
