-- 03_checks.sql : doi soat FuzzyFactoryDW voi so lieu goc (AGENTS.md muc 4).
-- Chay trong SSMS tren database FuzzyFactoryDW. Moi dong phai la PASS.
SET NOCOUNT ON;

WITH c AS (
    -- Buoc 3: staging
    SELECT 1 AS ord, 'B3 stg_website_sessions rows'   AS check_name, CAST(472871 AS DECIMAL(18,2)) AS expected, (SELECT CAST(COUNT(*) AS DECIMAL(18,2)) FROM dbo.stg_website_sessions)   AS actual
    UNION ALL SELECT 2, 'B3 stg_website_pageviews rows',  1188124, (SELECT COUNT(*) FROM dbo.stg_website_pageviews)
    UNION ALL SELECT 3, 'B3 stg_orders rows',             32313,   (SELECT COUNT(*) FROM dbo.stg_orders)
    UNION ALL SELECT 4, 'B3 stg_order_items rows',        40025,   (SELECT COUNT(*) FROM dbo.stg_order_items)
    UNION ALL SELECT 5, 'B3 stg_order_item_refunds rows', 1731,    (SELECT COUNT(*) FROM dbo.stg_order_item_refunds)
    UNION ALL SELECT 6, 'B3 stg_products rows',           4,       (SELECT COUNT(*) FROM dbo.stg_products)
    -- Buoc 4: trung gian
    UNION ALL SELECT 10, 'B4 stg_session_pv rows',             472871,  (SELECT COUNT(*) FROM dbo.stg_session_pv)
    UNION ALL SELECT 11, 'B4 SUM(pageview_count)',             1188124, (SELECT ISNULL(SUM(pageview_count),0) FROM dbo.stg_session_pv)
    UNION ALL SELECT 12, 'B4 SUM(is_bounce)',                  211640,  (SELECT ISNULL(SUM(is_bounce),0) FROM dbo.stg_session_pv)
    UNION ALL SELECT 13, 'B4 SUM(reached_cart)',               94953,   (SELECT ISNULL(SUM(reached_cart),0) FROM dbo.stg_session_pv)
    UNION ALL SELECT 14, 'B4 SUM(reached_billing)',            52058,   (SELECT ISNULL(SUM(reached_billing),0) FROM dbo.stg_session_pv)
    UNION ALL SELECT 15, 'B4 stg_session_clean rows',          472871,  (SELECT COUNT(*) FROM dbo.stg_session_clean)
    UNION ALL SELECT 16, 'B4 distinct channel_code',           9,       (SELECT COUNT(DISTINCT channel_code) FROM dbo.stg_session_clean)
    UNION ALL SELECT 17, 'B4 distinct landing_url',            6,       (SELECT COUNT(DISTINCT landing_url) FROM dbo.stg_session_clean)
    -- Buoc 5: dimension
    UNION ALL SELECT 20, 'B5 Dim_ChannelGroup rows', 4,    (SELECT COUNT(*) FROM dbo.Dim_ChannelGroup)
    UNION ALL SELECT 21, 'B5 Dim_Source rows',       6,    (SELECT COUNT(*) FROM dbo.Dim_Source)
    UNION ALL SELECT 22, 'B5 Dim_Campaign rows',     9,    (SELECT COUNT(*) FROM dbo.Dim_Campaign)
    UNION ALL SELECT 23, 'B5 Dim_Date rows',         1096, (SELECT COUNT(*) FROM dbo.Dim_Date)
    UNION ALL SELECT 24, 'B5 Dim_Device rows',       2,    (SELECT COUNT(*) FROM dbo.Dim_Device)
    UNION ALL SELECT 25, 'B5 Dim_VisitorType rows',  2,    (SELECT COUNT(*) FROM dbo.Dim_VisitorType)
    UNION ALL SELECT 26, 'B5 Dim_LandingPage rows',  6,    (SELECT COUNT(*) FROM dbo.Dim_LandingPage)
    UNION ALL SELECT 27, 'B5 Dim_Product rows (4 + No Order)', 5,  (SELECT COUNT(*) FROM dbo.Dim_Product)
    UNION ALL SELECT 28, 'B5 Dim_OrderMix rows (16 + No Order)', 17, (SELECT COUNT(*) FROM dbo.Dim_OrderMix)
    -- Buoc 6: fact
    UNION ALL SELECT 30, 'B6 Fact_Session rows',        472871,     (SELECT COUNT(*) FROM dbo.Fact_Session)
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
