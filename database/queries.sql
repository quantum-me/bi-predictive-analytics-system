-- ====================================================================
-- Production Analytical SQL Queries
-- Demonstrating Advanced Analytics, Window Functions & Amazon BI Standards
-- ====================================================================

-- Query 1: Year-over-Year (YoY) Revenue Growth with Window Functions
-- Business value: Assesses macro revenue momentum and quarterly seasonality.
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


-- Query 2: Rolling 3-Month Moving Average Sales
-- Business value: Smooths out monthly noise to reveal underlying demand baseline.
WITH MonthlyAgg AS (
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
    ROUND(
        AVG(MonthlySales) OVER (
            ORDER BY Year, Month 
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    ) AS Rolling_3M_Avg_Sales,
    ROUND(
        SUM(MonthlySales) OVER (
            PARTITION BY Year 
            ORDER BY Month 
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2
    ) AS YTD_Sales
FROM MonthlyAgg
ORDER BY Year, Month;


-- Query 3: Customer RFM Segmentation & Cohort Value
-- Business value: Identifies high-value enterprise accounts vs churning accounts.
WITH CustomerRFM AS (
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
    CustomerID,
    CustomerName,
    Segment,
    ROUND(RecencyDays, 0) AS RecencyDays,
    FrequencyOrders,
    ROUND(MonetarySales, 2) AS TotalSales,
    ROUND(TotalProfit, 2) AS TotalProfit,
    R_Score, F_Score, M_Score,
    CASE 
        WHEN R_Score >= 3 AND F_Score >= 3 AND M_Score >= 3 THEN 'Tier 1 - Champions'
        WHEN R_Score >= 2 AND F_Score >= 3 THEN 'Tier 2 - Loyal Regulars'
        WHEN R_Score <= 2 AND F_Score >= 3 THEN 'Tier 3 - At Risk High-Volume'
        WHEN R_Score >= 3 AND F_Score <= 2 THEN 'Tier 4 - Promising Newcomers'
        ELSE 'Tier 5 - Needs Nurturing'
    END AS CustomerSegmentTier
FROM RFM_Scores
ORDER BY TotalSales DESC
LIMIT 20;


-- Query 4: Negative Margin / Loss Leader Diagnostics (Pricing & Discount Friction)
-- Business value: Surfaces products where discounting is eroding profitability.
SELECT 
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
LIMIT 15;


-- Query 5: Pareto Analysis (80/20 Rule) for Product Sales Contribution
-- Business value: Focuses supply chain and merchandising on top 20% driver SKUs.
WITH ProductSales AS (
    SELECT 
        p.ProductID,
        p.ProductName,
        p.Category,
        ROUND(SUM(f.Sales), 2) AS ProductRevenue
    FROM fact_sales f
    JOIN dim_product p ON f.ProductID = p.ProductID
    GROUP BY p.ProductID, p.ProductName, p.Category
),
CumulativeSales AS (
    SELECT 
        ProductID,
        ProductName,
        Category,
        ProductRevenue,
        SUM(ProductRevenue) OVER (ORDER BY ProductRevenue DESC) AS RunningTotalRevenue,
        SUM(ProductRevenue) OVER () AS GrandTotalRevenue
    FROM ProductSales
)
SELECT 
    ProductID,
    ProductName,
    Category,
    ProductRevenue,
    ROUND((RunningTotalRevenue / GrandTotalRevenue) * 100, 2) AS CumulativeRevenuePct,
    CASE 
        WHEN (RunningTotalRevenue / GrandTotalRevenue) <= 0.80 THEN 'Class A (Top 80% Revenue)'
        WHEN (RunningTotalRevenue / GrandTotalRevenue) <= 0.95 THEN 'Class B (Next 15% Revenue)'
        ELSE 'Class C (Tail 5% Revenue)'
    END AS ABC_Classification
FROM CumulativeSales
ORDER BY ProductRevenue DESC
LIMIT 25;


-- Query 6: Fulfillment SLA & Shipping Performance
-- Business value: Operations SLA metrics by ShipMode.
SELECT 
    f.ShipMode,
    COUNT(f.RowID) AS TotalShipments,
    ROUND(AVG(f.ShippingDurationDays), 2) AS AvgDaysToShip,
    MIN(f.ShippingDurationDays) AS MinDays,
    MAX(f.ShippingDurationDays) AS MaxDays,
    ROUND(SUM(f.Sales), 2) AS TotalSalesFitted,
    ROUND(SUM(f.Profit), 2) AS TotalProfit
FROM fact_sales f
GROUP BY f.ShipMode
ORDER BY AvgDaysToShip ASC;
