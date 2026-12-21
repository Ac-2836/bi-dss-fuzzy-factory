::cover

# ACKNOWLEDGEMENTS {front}

We sincerely thank our lecturers, Nguyễn Thị Kim Phụng and Đỗ Ngọc Phúc, of the course Intelligent Applications and Decision Support (MSIS4263.R12.CTTT). Their lectures, lab sessions and feedback throughout the semester gave us the knowledge and the method to select data for a warehouse, build an OLAP cube, analyse it with several tools and turn the results into business decisions.

We also thank Maven Analytics for publishing the Maven Fuzzy Factory dataset, which made it possible to work on realistic e-commerce data. The project surely still has shortcomings, and we look forward to the lecturers' comments.

::right *The project team: Phạm Minh Quân – Nguyễn Trần Khải Hưng*

# ABSTRACT {front}

Maven Fuzzy Factory is an online store that sells teddy bears. Between March 2012 and March 2015 its website received 472,871 sessions, which produced 32,313 orders and 1.94 million USD of revenue. Almost all visitors arrive through paid search and social media ads, so management constantly has to decide where to spend the ad budget, how to bid on desktop and mobile, which landing page to keep, which product to push and whether cross-selling pays off.

This project builds a business intelligence system to support these decisions. A single flat dataset, one row per session, is loaded with SSIS (Flat File Source, Multicast, Sort, OLE DB Destination, no staging tables and no Lookup) into the `FuzzyFactoryDW` warehouse on SQL Server 2022. The warehouse follows a snowflake schema with one fact table, `Fact_Session`, and nine dimension tables, and passes 22 of 22 reconciliation checks. On top of it, an SSAS Multidimensional cube provides 6 dimensions, 19 measures and 18 calculated members, with every ratio computed as total divided by total.

Ten management questions about growth, channels, devices, landing pages, the purchase funnel, products, refunds, returning visitors, dependence on paid ads and cross-selling are answered with four tools on the same cube: the SSAS Cube Browser, MDX queries, Excel PivotTables and a four-page Power BI report with a live connection. All four tools match reference answers computed independently in Python for 10 of 10 questions. For data mining, sessions are clustered with K-Means and Agglomerative (Ward) clustering. Both algorithms find the same four visitor groups (ARI 0.754): 63% of sessions are new visitors from ads who leave without buying, while 15% of sessions go deep into the funnel and bring 87.5% of revenue. Each finding ends with a concrete recommendation, such as stopping the socialbook pilot campaign, bidding separately by device, redesigning the mobile checkout and using the Mini Bear as the default cross-sell product.

**Keywords:** business intelligence, data warehouse, SSIS, SSAS, OLAP cube, MDX, Power BI, clustering.

::toc

::lof

::lot

# LIST OF ABBREVIATIONS {front}

Table: Abbreviations {nolist}
| Abbreviation | Meaning |
|---|---|
| A/B test | Experiment that compares two versions of a page on similar traffic |
| ARI | Adjusted Rand Index |
| AOV | Average Order Value (revenue per order) |
| BI | Business Intelligence |
| COGS | Cost of Goods Sold |
| CSV | Comma-Separated Values (flat text file) |
| DSS | Decision Support System |
| DSV | Data Source View (SSAS) |
| DW | Data Warehouse |
| ETL | Extract, Transform, Load |
| KPI | Key Performance Indicator |
| MDX | Multidimensional Expressions (query language of SSAS) |
| MOLAP | Multidimensional OLAP (storage mode of the cube) |
| OLAP | Online Analytical Processing |
| ROI | Return on Investment |
| SSAS | SQL Server Analysis Services |
| SSIS | SQL Server Integration Services |
| SSMS | SQL Server Management Studio |
| YoY | Year over Year |

::body
