-- 02_create_all.sql : create the 10 tables of FuzzyFactoryDW as specified in 00_design.md.
-- Run ONCE in SSMS when building the warehouse (not part of the SSIS package).
-- The keys already exist in the dataset, so IDENTITY is not used.

-------------------- DIMENSION --------------------
-- Snowflake branch 1: Campaign -> Source -> ChannelGroup
CREATE TABLE dbo.Dim_ChannelGroup (
    ChannelGroupKey  INT NOT NULL PRIMARY KEY,
    ChannelGroupName VARCHAR(30) NOT NULL UNIQUE,
    IsPaid           BIT         NOT NULL
);

CREATE TABLE dbo.Dim_Source (
    SourceKey       INT NOT NULL PRIMARY KEY,
    SourceName      VARCHAR(30) NOT NULL,
    ChannelGroupKey INT NOT NULL REFERENCES dbo.Dim_ChannelGroup(ChannelGroupKey),
    CONSTRAINT UQ_Dim_Source UNIQUE (ChannelGroupKey, SourceName)
);

CREATE TABLE dbo.Dim_Campaign (
    CampaignKey  INT NOT NULL PRIMARY KEY,
    CampaignName VARCHAR(50)  NOT NULL,
    AdContent    VARCHAR(50)  NOT NULL,
    ChannelCode  VARCHAR(120) NOT NULL UNIQUE,
    SourceKey    INT NOT NULL REFERENCES dbo.Dim_Source(SourceKey)
);

-- Snowflake branch 2: OrderMix -> Product
CREATE TABLE dbo.Dim_Product (
    ProductKey  INT           NOT NULL PRIMARY KEY,   -- = product_id, 0 = No Order
    ProductName VARCHAR(100)  NOT NULL,
    LaunchDate  DATE          NULL,
    PriceUSD    DECIMAL(10,2) NOT NULL,
    CogsUSD     DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.Dim_OrderMix (
    OrderMixKey          INT          NOT NULL PRIMARY KEY,   -- primary*10 + cross-sell, 0 = No Order
    PrimaryProductKey    INT          NOT NULL REFERENCES dbo.Dim_Product(ProductKey),
    CrossSellProductKey  INT          NOT NULL,               -- 0 = no cross-sell item
    CrossSellProductName VARCHAR(100) NOT NULL,
    ItemCount            INT          NOT NULL,
    MixName              VARCHAR(150) NOT NULL
);

-- Flat dimensions
CREATE TABLE dbo.Dim_Date (
    DateKey      INT         NOT NULL PRIMARY KEY,  -- yyyymmdd
    FullDate     DATE        NOT NULL UNIQUE,
    DayOfMonth   INT         NOT NULL,
    [Month]      INT         NOT NULL,
    [MonthName]  VARCHAR(10) NOT NULL,
    MonthLabel   CHAR(7)     NOT NULL,              -- 2014-01
    [Quarter]    INT         NOT NULL,
    QuarterLabel CHAR(7)     NOT NULL,              -- 2014-Q1
    [Year]       INT         NOT NULL,
    [DayOfWeek]  INT         NOT NULL,              -- 1 = Monday ... 7 = Sunday
    [DayName]    VARCHAR(10) NOT NULL,
    IsWeekend    BIT         NOT NULL,
    WeekStart    DATE        NOT NULL               -- Monday of the week
);

CREATE TABLE dbo.Dim_Device (
    DeviceKey  INT NOT NULL PRIMARY KEY,
    DeviceType VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE dbo.Dim_VisitorType (
    VisitorTypeKey INT NOT NULL PRIMARY KEY,
    VisitorType    VARCHAR(10) NOT NULL UNIQUE
);

CREATE TABLE dbo.Dim_LandingPage (
    LandingPageKey INT NOT NULL PRIMARY KEY,
    LandingUrl     VARCHAR(100) NOT NULL UNIQUE,
    PageType       VARCHAR(20)  NOT NULL
);

-------------------- FACT --------------------
CREATE TABLE dbo.Fact_Session (
    SessionID            INT NOT NULL PRIMARY KEY,
    UserID               INT NOT NULL,
    DateKey              INT NOT NULL REFERENCES dbo.Dim_Date(DateKey),
    CampaignKey          INT NOT NULL REFERENCES dbo.Dim_Campaign(CampaignKey),
    DeviceKey            INT NOT NULL REFERENCES dbo.Dim_Device(DeviceKey),
    VisitorTypeKey       INT NOT NULL REFERENCES dbo.Dim_VisitorType(VisitorTypeKey),
    LandingPageKey       INT NOT NULL REFERENCES dbo.Dim_LandingPage(LandingPageKey),
    OrderMixKey          INT NOT NULL REFERENCES dbo.Dim_OrderMix(OrderMixKey),
    SessionCount         INT NOT NULL,
    PageviewCount        INT NOT NULL,
    IsBounce             INT NOT NULL,
    ReachedProducts      INT NOT NULL,
    ReachedProductPage   INT NOT NULL,
    ReachedCart          INT NOT NULL,
    ReachedShipping      INT NOT NULL,
    ReachedBilling       INT NOT NULL,
    IsOrder              INT NOT NULL,
    ItemsPurchased       INT NOT NULL,
    Revenue              DECIMAL(10,2) NOT NULL,
    COGS                 DECIMAL(10,2) NOT NULL,
    PrimaryRevenue       DECIMAL(10,2) NOT NULL,
    CrossSellRevenue     DECIMAL(10,2) NOT NULL,
    RefundItems          INT NOT NULL,
    PrimaryRefundItems   INT NOT NULL,
    CrossSellRefundItems INT NOT NULL,
    RefundAmount         DECIMAL(10,2) NOT NULL
);
