PRAGMA foreign_keys = OFF;

-- Drop child fact tables first
DROP TABLE IF EXISTS fact_forecasts;
DROP TABLE IF EXISTS fact_sales;

-- Drop parent dimension tables
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_geography;
DROP TABLE IF EXISTS dim_date;

-- 1. Dim_Customer
CREATE TABLE dim_customer (
    CustomerID VARCHAR(20) PRIMARY KEY,
    CustomerName VARCHAR(100) NOT NULL,
    Segment VARCHAR(50) NOT NULL
);

-- 2. Dim_Product
CREATE TABLE dim_product (
    ProductID VARCHAR(30) PRIMARY KEY,
    ProductName VARCHAR(255) NOT NULL,
    Category VARCHAR(50) NOT NULL,
    SubCategory VARCHAR(50) NOT NULL
);

-- 3. Dim_Geography
CREATE TABLE dim_geography (
    GeographyKey INTEGER PRIMARY KEY AUTOINCREMENT,
    PostalCode INTEGER,
    City VARCHAR(100) NOT NULL,
    State VARCHAR(100) NOT NULL,
    Region VARCHAR(50) NOT NULL,
    Country VARCHAR(50) NOT NULL
);

-- 4. Dim_Date
CREATE TABLE dim_date (
    DateKey INTEGER PRIMARY KEY,
    Date DATE NOT NULL,
    Year INTEGER NOT NULL,
    Quarter INTEGER NOT NULL,
    QuarterName VARCHAR(5) NOT NULL,
    Month INTEGER NOT NULL,
    MonthName VARCHAR(20) NOT NULL,
    MonthShort VARCHAR(5) NOT NULL,
    YearMonth VARCHAR(10) NOT NULL,
    WeekOfYear INTEGER NOT NULL,
    DayOfWeek INTEGER NOT NULL,
    DayName VARCHAR(15) NOT NULL,
    IsWeekend INTEGER NOT NULL
);

-- 5. Fact_Sales
CREATE TABLE fact_sales (
    RowID INTEGER PRIMARY KEY,
    OrderID VARCHAR(30) NOT NULL,
    OrderDate DATE NOT NULL,
    ShipDate DATE NOT NULL,
    ShipMode VARCHAR(50) NOT NULL,
    CustomerID VARCHAR(20) NOT NULL,
    ProductID VARCHAR(30) NOT NULL,
    PostalCode INTEGER,
    Sales REAL NOT NULL,
    Quantity INTEGER NOT NULL,
    Discount REAL NOT NULL,
    Profit REAL NOT NULL,
    ShippingDurationDays INTEGER NOT NULL,
    ProfitMargin REAL NOT NULL,
    UnitSellingPrice REAL NOT NULL,
    DiscountAmount REAL NOT NULL,
    DateKey INTEGER NOT NULL,
    FOREIGN KEY (CustomerID) REFERENCES dim_customer (CustomerID),
    FOREIGN KEY (ProductID) REFERENCES dim_product (ProductID),
    FOREIGN KEY (DateKey) REFERENCES dim_date (DateKey)
);

-- 6. Fact_Forecasts (ML Prediction & Scenario Planning storage)
DROP TABLE IF EXISTS fact_forecasts;
CREATE TABLE fact_forecasts (
    ForecastID INTEGER PRIMARY KEY AUTOINCREMENT,
    ForecastDate DATE NOT NULL,
    YearMonth VARCHAR(10),
    ModelName VARCHAR(50) NOT NULL,
    Scenario VARCHAR(20) NOT NULL, -- 'Expected', 'Best Case', 'Worst Case'
    Category VARCHAR(50) NOT NULL,
    PredictedSales REAL NOT NULL,
    LowerBoundSales REAL,
    UpperBoundSales REAL,
    ConfidenceInterval REAL,
    GeneratedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for Fast Query Performance
CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(OrderDate);
CREATE INDEX IF NOT EXISTS idx_fact_sales_cust ON fact_sales(CustomerID);
CREATE INDEX IF NOT EXISTS idx_fact_sales_prod ON fact_sales(ProductID);
CREATE INDEX IF NOT EXISTS idx_fact_forecasts_date ON fact_forecasts(ForecastDate);

-- ====================================================================
-- ANALYTICAL VIEWS
-- ====================================================================

-- View 1: Monthly Sales, Profit & Run-Rate
DROP VIEW IF EXISTS vw_monthly_sales_summary;
CREATE VIEW vw_monthly_sales_summary AS
SELECT 
    d.Year,
    d.Month,
    d.YearMonth,
    COUNT(DISTINCT f.OrderID) AS TotalOrders,
    COUNT(DISTINCT f.CustomerID) AS ActiveCustomers,
    ROUND(SUM(f.Sales), 2) AS TotalRevenue,
    ROUND(SUM(f.Profit), 2) AS TotalProfit,
    ROUND(AVG(f.Discount) * 100, 2) AS AvgDiscountPct,
    ROUND((SUM(f.Profit) / NULLIF(SUM(f.Sales), 0)) * 100, 2) AS OverallProfitMarginPct,
    SUM(f.Quantity) AS TotalUnitsSold
FROM fact_sales f
JOIN dim_date d ON f.DateKey = d.DateKey
GROUP BY d.Year, d.Month, d.YearMonth
ORDER BY d.YearMonth;

-- View 2: Category and Sub-Category Performance
DROP VIEW IF EXISTS vw_category_profitability;
CREATE VIEW vw_category_profitability AS
SELECT 
    p.Category,
    p.SubCategory,
    ROUND(SUM(f.Sales), 2) AS TotalSales,
    ROUND(SUM(f.Profit), 2) AS TotalProfit,
    ROUND((SUM(f.Profit) / NULLIF(SUM(f.Sales), 0)) * 100, 2) AS ProfitMarginPct,
    ROUND(AVG(f.Discount) * 100, 2) AS AvgDiscountPct,
    SUM(f.Quantity) AS TotalVolume,
    COUNT(DISTINCT f.OrderID) AS OrderCount
FROM fact_sales f
JOIN dim_product p ON f.ProductID = p.ProductID
GROUP BY p.Category, p.SubCategory
ORDER BY TotalSales DESC;

-- View 3: Customer Value Segmentation (RFM Pre-Calculation)
DROP VIEW IF EXISTS vw_customer_rfm_summary;
CREATE VIEW vw_customer_rfm_summary AS
SELECT 
    c.CustomerID,
    c.CustomerName,
    c.Segment,
    MAX(f.OrderDate) AS LastOrderDate,
    COUNT(DISTINCT f.OrderID) AS Frequency,
    ROUND(SUM(f.Sales), 2) AS MonetaryValue,
    ROUND(SUM(f.Profit), 2) AS TotalProfitContributed,
    ROUND(AVG(f.Sales), 2) AS AvgOrderValue
FROM fact_sales f
JOIN dim_customer c ON f.CustomerID = c.CustomerID
GROUP BY c.CustomerID, c.CustomerName, c.Segment;
