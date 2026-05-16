USE PharmaIQ;
GO

DROP TABLE IF EXISTS FdaDrugShortages;
GO

CREATE TABLE FdaDrugShortages (
    FDARecordID INT IDENTITY(1,1) PRIMARY KEY,
    PackageNDC NVARCHAR(100),
    GenericName NVARCHAR(MAX),
    ProprietaryName NVARCHAR(MAX),
    CompanyName NVARCHAR(MAX),
    Presentation NVARCHAR(MAX),
    UpdateType NVARCHAR(100),
    Availability NVARCHAR(MAX),
    RelatedInfo NVARCHAR(MAX),
    ShortageReason NVARCHAR(MAX),
    TherapeuticCategory NVARCHAR(MAX),
    DosageForm NVARCHAR(255),
    Strength NVARCHAR(MAX),
    Status NVARCHAR(100),
    UpdateDate NVARCHAR(50),
    ChangeDate NVARCHAR(50),
    DiscontinuedDate NVARCHAR(50),
    InitialPostingDate NVARCHAR(50),
    FetchedAt DATETIME DEFAULT GETDATE()
);
GO