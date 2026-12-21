-- 01_drop_all.sql : drop every table of FuzzyFactoryDW (children first, then parents).
-- Run by hand in SSMS only when the warehouse must be rebuilt from scratch (not part of the SSIS package).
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
