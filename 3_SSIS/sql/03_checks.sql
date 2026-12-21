-- 03_checks.sql : reconcile FuzzyFactoryDW with the dataset totals (AGENTS.md section 4).
-- Run in SSMS on database FuzzyFactoryDW. Every row must be PASS.
SET NOCOUNT ON;

WITH c AS (
    -- Step 5: dimensions
    SELECT 20 AS ord, 'B5 Dim_ChannelGroup rows' AS check_name, CAST(4 AS DECIMAL(18,2)) AS expected, (SELECT CAST(COUNT(*) AS DECIMAL(18,2)) FROM dbo.Dim_ChannelGroup) AS actual
    UNION ALL SELECT 21, 'B5 Dim_Source rows',       6,    (SELECT COUNT(*) FROM dbo.Dim_Source)
    UNION ALL SELECT 22, 'B5 Dim_Campaign rows',     9,    (SELECT COUNT(*) FROM dbo.Dim_Campaign)
    UNION ALL SELECT 23, 'B5 Dim_Date rows',         1096, (SELECT COUNT(*) FROM dbo.Dim_Date)
    UNION ALL SELECT 24, 'B5 Dim_Device rows',       2,    (SELECT COUNT(*) FROM dbo.Dim_Device)
    UNION ALL SELECT 25, 'B5 Dim_VisitorType rows',  2,    (SELECT COUNT(*) FROM dbo.Dim_VisitorType)
    UNION ALL SELECT 26, 'B5 Dim_LandingPage rows',  6,    (SELECT COUNT(*) FROM dbo.Dim_LandingPage)
    UNION ALL SELECT 27, 'B5 Dim_Product rows (4 + No Order)', 5,  (SELECT COUNT(*) FROM dbo.Dim_Product)
    UNION ALL SELECT 28, 'B5 Dim_OrderMix rows (16 + No Order)', 17, (SELECT COUNT(*) FROM dbo.Dim_OrderMix)
    -- Step 6: fact
    UNION ALL SELECT 30, 'B6 Fact_Session rows',        472871,     (SELECT COUNT(*) FROM dbo.Fact_Session)
    UNION ALL SELECT 29, 'B6 SUM(ReachedCart)', 94953, (SELECT ISNULL(SUM(ReachedCart),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 31, 'B6 SUM(PageviewCount)',       1188124,    (SELECT ISNULL(SUM(PageviewCount),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 32, 'B6 SUM(IsBounce)',            211640,     (SELECT ISNULL(SUM(IsBounce),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 33, 'B6 SUM(IsOrder)',             32313,      (SELECT ISNULL(SUM(IsOrder),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 34, 'B6 SUM(ItemsPurchased)',      40025,      (SELECT ISNULL(SUM(ItemsPurchased),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 35, 'B6 SUM(Revenue)',             1938509.75, (SELECT ISNULL(SUM(Revenue),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 36, 'B6 SUM(COGS)',                722370.25,  (SELECT ISNULL(SUM(COGS),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 37, 'B6 SUM(Primary+CrossSell Revenue)', 1938509.75, (SELECT ISNULL(SUM(PrimaryRevenue + CrossSellRevenue),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 38, 'B6 SUM(RefundItems)',         1731,       (SELECT ISNULL(SUM(RefundItems),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 39, 'B6 SUM(Primary+CrossSell RefundItems)', 1731, (SELECT ISNULL(SUM(PrimaryRefundItems + CrossSellRefundItems),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 40, 'B6 SUM(RefundAmount)',        85338.69,   (SELECT ISNULL(SUM(RefundAmount),0) FROM dbo.Fact_Session)
    UNION ALL SELECT 41, 'B6 Conversion % (x100)',      6.83,       (SELECT CAST(ROUND(100.0 * SUM(IsOrder) / NULLIF(COUNT(*),0), 2) AS DECIMAL(18,2)) FROM dbo.Fact_Session)
)
SELECT check_name, expected, actual,
       CASE WHEN actual = expected THEN 'PASS' ELSE 'FAIL' END AS result
FROM c
ORDER BY ord;
