USE PharmaIQ;
GO

DROP TABLE IF EXISTS ProductFdaShortageMatches;
GO

CREATE TABLE ProductFdaShortageMatches (
    MatchID INT IDENTITY(1,1) PRIMARY KEY,
    ProductID INT,
    ProductName NVARCHAR(4000),
    CategoryName NVARCHAR(1000),
    SupplierName NVARCHAR(4000),

    FDARecordID INT,
    GenericName NVARCHAR(4000),
    ProprietaryName NVARCHAR(4000),
    CompanyName NVARCHAR(4000),
    Status NVARCHAR(1000),
    ShortageReason NVARCHAR(4000),
    TherapeuticCategory NVARCHAR(4000),
    DosageForm NVARCHAR(1000),

    MatchScore DECIMAL(5,2),
    MatchType NVARCHAR(100),
    BusinessRecommendation NVARCHAR(4000),

    MatchedAt DATETIME DEFAULT GETDATE()
);
GO