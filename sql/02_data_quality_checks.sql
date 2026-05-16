USE PharmaIQ;
GO

-- 1. Check number of records in each table
SELECT 'Categories' AS TableName, COUNT(*) AS TotalRows FROM Categories
UNION ALL
SELECT 'Suppliers', COUNT(*) FROM Suppliers
UNION ALL
SELECT 'Products', COUNT(*) FROM Products
UNION ALL
SELECT 'Sales', COUNT(*) FROM Sales;
GO

-- 2. Check products with missing prices
SELECT *
FROM Products
WHERE UnitPrice IS NULL 
   OR CostPrice IS NULL;
GO

-- 3. Check products with negative or zero stock
SELECT *
FROM Products
WHERE StockQuantity < 0;
GO

-- 4. Check products where cost price is higher than selling price
SELECT 
    ProductID,
    ProductName,
    CostPrice,
    UnitPrice
FROM Products
WHERE CostPrice > UnitPrice;
GO

-- 5. Check low-stock products
SELECT 
    ProductID,
    ProductName,
    StockQuantity,
    ReorderLevel
FROM Products
WHERE StockQuantity <= ReorderLevel
ORDER BY StockQuantity ASC;
GO

-- 6. Check near-expiry or expired products
SELECT 
    ProductID,
    ProductName,
    StockQuantity,
    ExpiryDate,
    DATEDIFF(DAY, GETDATE(), ExpiryDate) AS DaysUntilExpiry
FROM Products
WHERE ExpiryDate <= DATEADD(MONTH, 3, GETDATE())
ORDER BY ExpiryDate ASC;
GO

-- 7. Check invalid sales quantities
SELECT *
FROM Sales
WHERE QuantitySold <= 0;
GO

-- 8. Check products with no sales
SELECT 
    p.ProductID,
    p.ProductName
FROM Products p
LEFT JOIN Sales s 
    ON p.ProductID = s.ProductID
WHERE s.SaleID IS NULL;
GO

-- 9. Check supplier delay risks
SELECT 
    SupplierID,
    SupplierName,
    Country,
    AverageDelayDays
FROM Suppliers
WHERE AverageDelayDays >= 10
ORDER BY AverageDelayDays DESC;
GO