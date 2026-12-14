-- 01_drop_all.sql : xoa toan bo bang cua FuzzyFactoryDW (con truoc, cha sau).
-- Dung trong Execute SQL Task "DROP ALL TABLES". Chay lai nhieu lan khong loi.
DROP TABLE IF EXISTS dbo.Fact_Session;

DROP TABLE IF EXISTS dbo.Dim_OrderMix;
DROP TABLE IF EXISTS dbo.Dim_Product;
DROP TABLE IF EXISTS dbo.Dim_Campaign;
DROP TABLE IF EXISTS dbo.Dim_Source;
DROP TABLE IF EXISTS dbo.Dim_ChannelGroup;
DROP TABLE IF EXISTS dbo.Dim_Date;
DROP TABLE IF EXISTS dbo.Dim_Device;
DROP TABLE IF EXISTS dbo.Dim_VisitorType;
DROP TABLE IF EXISTS dbo.Dim_LandingPage;

DROP TABLE IF EXISTS dbo.stg_session_clean;
DROP TABLE IF EXISTS dbo.stg_session_pv;
DROP TABLE IF EXISTS dbo.stg_website_sessions;
DROP TABLE IF EXISTS dbo.stg_website_pageviews;
DROP TABLE IF EXISTS dbo.stg_orders;
DROP TABLE IF EXISTS dbo.stg_order_items;
DROP TABLE IF EXISTS dbo.stg_order_item_refunds;
DROP TABLE IF EXISTS dbo.stg_products;
