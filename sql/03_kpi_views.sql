USE PharmaIQ;
GO

DROP VIEW IF EXISTS vw_ProductPerformance;
GO

CREATE VIEW vw_ProductPerformance AS
SELECT
    p.ProductID,
    p.ProductName,
    c.CategoryName,
    sp.SupplierName,
    SUM(s.QuantitySold) AS TotalQuantitySold,
    SUM(s.QuantitySold * p.UnitPrice * (1 - s.Discount)) AS TotalRevenue,
    SUM(s.QuantitySold * (p.UnitPrice - p.CostPrice) * (1 - s.Discount)) AS TotalProfit
FROM Sales s
JOIN Products p
    ON s.ProductID = p.ProductID
JOIN Categories c
    ON p.CategoryID = c.CategoryID
JOIN Suppliers sp
    ON p.SupplierID = sp.SupplierID
GROUP BY
    p.ProductID,
    p.ProductName,
    c.CategoryName,
    sp.SupplierName;
GO


DROP VIEW IF EXISTS vw_CategoryPerformance;
GO

CREATE VIEW vw_CategoryPerformance AS
SELECT
    c.CategoryName,
    SUM(s.QuantitySold) AS TotalQuantitySold,
    SUM(s.QuantitySold * p.UnitPrice * (1 - s.Discount)) AS TotalRevenue,
    SUM(s.QuantitySold * (p.UnitPrice - p.CostPrice) * (1 - s.Discount)) AS TotalProfit
FROM Sales s
JOIN Products p
    ON s.ProductID = p.ProductID
JOIN Categories c
    ON p.CategoryID = c.CategoryID
GROUP BY
    c.CategoryName;
GO


DROP VIEW IF EXISTS vw_StockRisk;
GO

CREATE VIEW vw_StockRisk AS
SELECT
    p.ProductID,
    p.ProductName,
    c.CategoryName,
    p.StockQuantity,
    p.ReorderLevel,
    CASE
        WHEN p.StockQuantity <= p.ReorderLevel THEN 'High Risk'
        WHEN p.StockQuantity <= p.ReorderLevel * 2 THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS StockRisk
FROM Products p
JOIN Categories c
    ON p.CategoryID = c.CategoryID;
GO


DROP VIEW IF EXISTS vw_ExpiryRisk;
GO

CREATE VIEW vw_ExpiryRisk AS
SELECT
    ProductID,
    ProductName,
    StockQuantity,
    ExpiryDate,
    DATEDIFF(DAY, GETDATE(), ExpiryDate) AS DaysUntilExpiry,
    CASE
        WHEN ExpiryDate < GETDATE() THEN 'Expired'
        WHEN ExpiryDate <= DATEADD(MONTH, 3, GETDATE()) THEN 'Near Expiry'
        ELSE 'Safe'
    END AS ExpiryRisk
FROM Products;
GO


DROP VIEW IF EXISTS vw_SupplierRisk;
GO

CREATE VIEW vw_SupplierRisk AS
SELECT
    sp.SupplierID,
    sp.SupplierName,
    sp.Country,
    sp.AverageDelayDays,
    COUNT(p.ProductID) AS NumberOfProducts,
    SUM(p.StockQuantity) AS TotalStockManaged,
    CASE
        WHEN sp.AverageDelayDays >= 10 THEN 'High Delay Risk'
        WHEN sp.AverageDelayDays >= 6 THEN 'Medium Delay Risk'
        ELSE 'Low Delay Risk'
    END AS SupplierRisk
FROM Suppliers sp
JOIN Products p
    ON sp.SupplierID = p.SupplierID
GROUP BY
    sp.SupplierID,
    sp.SupplierName,
    sp.Country,
    sp.AverageDelayDays;
GO


DROP VIEW IF EXISTS vw_MonthlyRevenue;
GO

CREATE VIEW vw_MonthlyRevenue AS
SELECT
    YEAR(s.SaleDate) AS SalesYear,
    MONTH(s.SaleDate) AS SalesMonth,
    SUM(s.QuantitySold * p.UnitPrice * (1 - s.Discount)) AS MonthlyRevenue,
    SUM(s.QuantitySold * (p.UnitPrice - p.CostPrice) * (1 - s.Discount)) AS MonthlyProfit,
    SUM(s.QuantitySold) AS MonthlyUnitsSold
FROM Sales s
JOIN Products p
    ON s.ProductID = p.ProductID
GROUP BY
    YEAR(s.SaleDate),
    MONTH(s.SaleDate);
GO


DROP VIEW IF EXISTS vw_RegionalPerformance;
GO

CREATE VIEW vw_RegionalPerformance AS
SELECT
    s.Region,
    SUM(s.QuantitySold) AS TotalUnitsSold,
    SUM(s.QuantitySold * p.UnitPrice * (1 - s.Discount)) AS TotalRevenue,
    SUM(s.QuantitySold * (p.UnitPrice - p.CostPrice) * (1 - s.Discount)) AS TotalProfit
FROM Sales s
JOIN Products p
    ON s.ProductID = p.ProductID
GROUP BY
    s.Region;
GO