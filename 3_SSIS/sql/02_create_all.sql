-- 02_create_all.sql : tao toan bo bang cua FuzzyFactoryDW theo 00_design.md.
-- Dung trong Execute SQL Task "CREATE ALL TABLES" (chay sau 01_drop_all.sql). Khong dung GO.

-------------------- STAGING (giong CSV) --------------------
CREATE TABLE dbo.stg_website_sessions (
    website_session_id INT          NOT NULL PRIMARY KEY,
    created_at         DATETIME     NOT NULL,
    user_id            INT          NOT NULL,
    is_repeat_session  INT          NOT NULL,
    utm_source         VARCHAR(50)  NULL,   -- giu nguyen chuoi 'NULL' tu CSV
    utm_campaign       VARCHAR(50)  NULL,
    utm_content        VARCHAR(50)  NULL,
    device_type        VARCHAR(20)  NULL,
    http_referer       VARCHAR(100) NULL
);

CREATE TABLE dbo.stg_website_pageviews (
    website_pageview_id INT          NOT NULL PRIMARY KEY,
    created_at          DATETIME     NOT NULL,
    website_session_id  INT          NOT NULL,
    pageview_url        VARCHAR(100) NOT NULL
);

CREATE TABLE dbo.stg_orders (
    order_id           INT           NOT NULL PRIMARY KEY,
    created_at         DATETIME      NOT NULL,
    website_session_id INT           NOT NULL,
    user_id            INT           NOT NULL,
    primary_product_id INT           NOT NULL,
    items_purchased    INT           NOT NULL,
    price_usd          DECIMAL(10,2) NOT NULL,
    cogs_usd           DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.stg_order_items (
    order_item_id   INT           NOT NULL PRIMARY KEY,
    created_at      DATETIME      NOT NULL,
    order_id        INT           NOT NULL,
    product_id      INT           NOT NULL,
    is_primary_item INT           NOT NULL,
    price_usd       DECIMAL(10,2) NOT NULL,
    cogs_usd        DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.stg_order_item_refunds (
    order_item_refund_id INT           NOT NULL PRIMARY KEY,
    created_at           DATETIME      NOT NULL,
    order_item_id        INT           NOT NULL,
    order_id             INT           NOT NULL,
    refund_amount_usd    DECIMAL(10,2) NOT NULL
);

CREATE TABLE dbo.stg_products (
    product_id   INT          NOT NULL PRIMARY KEY,
    created_at   DATETIME     NOT NULL,
    product_name VARCHAR(100) NOT NULL
);

-------------------- TRUNG GIAN (1 dong / session) --------------------
CREATE TABLE dbo.stg_session_pv (
    website_session_id   INT          NOT NULL PRIMARY KEY,
    pageview_count       INT          NOT NULL,
    first_pv_id          INT          NOT NULL,
    landing_url          VARCHAR(100) NOT NULL,
    is_bounce            INT          NOT NULL,
    reached_products     INT          NOT NULL,
    reached_product_page INT          NOT NULL,
    reached_cart         INT          NOT NULL,
    reached_shipping     INT          NOT NULL,
    reached_billing      INT          NOT NULL
);

CREATE TABLE dbo.stg_session_clean (
    website_session_id   INT          NOT NULL PRIMARY KEY,
    created_at           DATETIME     NOT NULL,
    user_id              INT          NOT NULL,
    date_key             INT          NOT NULL,
    device_type          VARCHAR(20)  NOT NULL,
    visitor_type         VARCHAR(10)  NOT NULL,
    channel_group        VARCHAR(30)  NOT NULL,
    source_name          VARCHAR(30)  NOT NULL,
    campaign_name        VARCHAR(50)  NOT NULL,
    ad_content           VARCHAR(50)  NOT NULL,
    channel_code         VARCHAR(120) NOT NULL,
    landing_url          VARCHAR(100) NOT NULL,
    pageview_count       INT          NOT NULL,
    is_bounce            INT          NOT NULL,
    reached_products     INT          NOT NULL,
    reached_product_page INT          NOT NULL,
    reached_cart         INT          NOT NULL,
    reached_shipping     INT          NOT NULL,
    reached_billing      INT          NOT NULL
);

-------------------- DIMENSION --------------------
-- Nhanh snowflake 1: Campaign -> Source -> ChannelGroup
CREATE TABLE dbo.Dim_ChannelGroup (
    ChannelGroupKey  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    ChannelGroupName VARCHAR(30) NOT NULL UNIQUE,
    IsPaid           BIT         NOT NULL
);

CREATE TABLE dbo.Dim_Source (
    SourceKey       INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    SourceName      VARCHAR(30) NOT NULL,
    ChannelGroupKey INT NOT NULL REFERENCES dbo.Dim_ChannelGroup(ChannelGroupKey),
    CONSTRAINT UQ_Dim_Source UNIQUE (ChannelGroupKey, SourceName)
);

CREATE TABLE dbo.Dim_Campaign (
    CampaignKey  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    CampaignName VARCHAR(50)  NOT NULL,
    AdContent    VARCHAR(50)  NOT NULL,
    ChannelCode  VARCHAR(120) NOT NULL UNIQUE,
    SourceKey    INT NOT NULL REFERENCES dbo.Dim_Source(SourceKey)
);

-- Nhanh snowflake 2: OrderMix -> Product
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
    CrossSellProductKey  INT          NOT NULL,               -- 0 = khong mua kem
    CrossSellProductName VARCHAR(100) NOT NULL,
    ItemCount            INT          NOT NULL,
    MixName              VARCHAR(150) NOT NULL
);

-- Cac dimension phang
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
    [DayOfWeek]  INT         NOT NULL,              -- 1 = Thu Hai ... 7 = Chu nhat
    [DayName]    VARCHAR(10) NOT NULL,
    IsWeekend    BIT         NOT NULL,
    WeekStart    DATE        NOT NULL               -- Thu Hai dau tuan
);

CREATE TABLE dbo.Dim_Device (
    DeviceKey  INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    DeviceType VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE dbo.Dim_VisitorType (
    VisitorTypeKey INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    VisitorType    VARCHAR(10) NOT NULL UNIQUE
);

CREATE TABLE dbo.Dim_LandingPage (
    LandingPageKey INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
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
