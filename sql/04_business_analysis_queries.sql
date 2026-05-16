USE PharmaIQ;
GO

-- 1. Executive KPI Summary
SELECT
    SUM(TotalRevenue) AS TotalRevenue,
    SUM(TotalProfit) AS TotalProfit,
    SUM(TotalQuantitySold) AS TotalUnitsSold
FROM vw_ProductPerformance;
GO


-- 2. Top 10 Products by Revenue
SELECT TOP 10
    ProductName,
    CategoryName,
    SupplierName,
    TotalQuantitySold,
    TotalRevenue,
    TotalProfit
FROM vw_ProductPerformance
ORDER BY TotalRevenue DESC;
GO


-- 3. Top 10 Products by Profit
SELECT TOP 10
    ProductName,
    CategoryName,
    SupplierName,
    TotalQuantitySold,
    TotalRevenue,
    TotalProfit
FROM vw_ProductPerformance
ORDER BY TotalProfit DESC;
GO


-- 4. Category Performance
SELECT
    CategoryName,
    TotalQuantitySold,
    TotalRevenue,
    TotalProfit
FROM vw_CategoryPerformance
ORDER BY TotalRevenue DESC;
GO


-- 5. High and Medium Stock Risk Products
SELECT
    ProductName,
    CategoryName,
    StockQuantity,
    ReorderLevel,
    StockRisk
FROM vw_StockRisk
WHERE StockRisk IN ('High Risk', 'Medium Risk')
ORDER BY 
    CASE 
        WHEN StockRisk = 'High Risk' THEN 1
        WHEN StockRisk = 'Medium Risk' THEN 2
        ELSE 3
    END,
    StockQuantity ASC;
GO


-- 6. Expired and Near-Expiry Products
SELECT
    ProductName,
    StockQuantity,
    ExpiryDate,
    DaysUntilExpiry,
    ExpiryRisk
FROM vw_ExpiryRisk
WHERE ExpiryRisk IN ('Expired', 'Near Expiry')
ORDER BY DaysUntilExpiry ASC;
GO


-- 7. Supplier Risk Analysis
SELECT
    SupplierName,
    Country,
    AverageDelayDays,
    NumberOfProducts,
    TotalStockManaged,
    SupplierRisk
FROM vw_SupplierRisk
ORDER BY
    CASE
        WHEN SupplierRisk = 'High Delay Risk' THEN 1
        WHEN SupplierRisk = 'Medium Delay Risk' THEN 2
        ELSE 3
    END,
    AverageDelayDays DESC;
GO


-- 8. Monthly Revenue Trend
SELECT
    SalesYear,
    SalesMonth,
    MonthlyRevenue,
    MonthlyProfit,
    MonthlyUnitsSold
FROM vw_MonthlyRevenue
ORDER BY SalesYear, SalesMonth;
GO


-- 9. Regional Performance
SELECT
    Region,
    TotalUnitsSold,
    TotalRevenue,
    TotalProfit
FROM vw_RegionalPerformance
ORDER BY TotalRevenue DESC;
GO


-- 10. Products with High Sales but Low Stock
SELECT
    pp.ProductName,
    pp.CategoryName,
    pp.TotalQuantitySold,
    sr.StockQuantity,
    sr.ReorderLevel,
    sr.StockRisk,
    pp.TotalRevenue
FROM vw_ProductPerformance pp
JOIN vw_StockRisk sr
    ON pp.ProductID = sr.ProductID
WHERE sr.StockRisk IN ('High Risk', 'Medium Risk')
ORDER BY pp.TotalQuantitySold DESC;
GO


-- 11. Products that may need business action
SELECT
    pp.ProductName,
    pp.CategoryName,
    pp.SupplierName,
    pp.TotalRevenue,
    pp.TotalProfit,
    sr.StockQuantity,
    sr.ReorderLevel,
    sr.StockRisk,
    er.ExpiryDate,
    er.DaysUntilExpiry,
    er.ExpiryRisk
FROM vw_ProductPerformance pp
JOIN vw_StockRisk sr
    ON pp.ProductID = sr.ProductID
JOIN vw_ExpiryRisk er
    ON pp.ProductID = er.ProductID
WHERE sr.StockRisk IN ('High Risk', 'Medium Risk')
   OR er.ExpiryRisk IN ('Expired', 'Near Expiry')
ORDER BY pp.TotalRevenue DESC;
GO