USE PharmaIQ;
GO

DROP TABLE IF EXISTS Sales;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Suppliers;
DROP TABLE IF EXISTS Categories;
GO

CREATE TABLE Categories (
    CategoryID INT PRIMARY KEY,
    CategoryName VARCHAR(100) NOT NULL
);
GO

CREATE TABLE Suppliers (
    SupplierID INT PRIMARY KEY,
    SupplierName VARCHAR(150) NOT NULL,
    Country VARCHAR(100),
    AverageDelayDays INT
);
GO

CREATE TABLE Products (
    ProductID INT PRIMARY KEY,
    ProductName VARCHAR(150) NOT NULL,
    CategoryID INT NOT NULL,
    SupplierID INT NOT NULL,
    UnitPrice DECIMAL(10,2),
    CostPrice DECIMAL(10,2),
    StockQuantity INT,
    ReorderLevel INT,
    ExpiryDate DATE,

    CONSTRAINT FK_Products_Categories
        FOREIGN KEY (CategoryID) REFERENCES Categories(CategoryID),

    CONSTRAINT FK_Products_Suppliers
        FOREIGN KEY (SupplierID) REFERENCES Suppliers(SupplierID)
);
GO

CREATE TABLE Sales (
    SaleID INT PRIMARY KEY,
    ProductID INT NOT NULL,
    SaleDate DATE,
    QuantitySold INT,
    Discount DECIMAL(5,2),
    CustomerType VARCHAR(100),
    Region VARCHAR(100),

    CONSTRAINT FK_Sales_Products
        FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
);
GO