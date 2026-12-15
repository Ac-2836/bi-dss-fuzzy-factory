-- 01_drop_all.sql : xoa toan bo bang cua FuzzyFactoryDW (con truoc, cha sau).
-- Chi chay tay trong SSMS khi can dung lai kho tu dau (khong dua vao package SSIS).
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
