# CHAPTER 1. PROBLEM AND DATA OVERVIEW

> Draft by B (Minh Quân). Budget about 9 pages. Every figure has been checked against `4_SSAS/mdx/expected/`.

## 1.1. Business context

Maven Fuzzy Factory is an online store selling teddy bears. Its website opened in March 2012. The store started with a single product and then launched three more:

| Product | Launch date | Price (USD) | Cost of goods (USD) |
|---|---|---|---|
| The Original Mr. Fuzzy | 19/03/2012 | 49.99 | 19.49 |
| The Forever Love Bear | 06/01/2013 | 59.99 | 22.49 |
| The Birthday Sugar Panda | 12/12/2013 | 45.99 | 14.49 |
| The Hudson River Mini Bear | 05/02/2014 | 29.99 | 9.49 |

Almost all customers reach the website through search engine ads (gsearch, bsearch) and social media (socialbook). From September 2013, customers can add a second product to the same order (cross-sell).

Management has to make marketing decisions all the time: which channel deserves the ad budget, how bids should differ between desktop and mobile, which landing page to keep after each A/B test, which product to push, and whether cross-selling raises the order value. Before this project, these questions had to be answered by querying separate transaction tables by hand.

## 1.2. Goals of the decision support system

The project builds a BI system with 4 layers:

1. A **data warehouse**, `FuzzyFactoryDW`, on SQL Server, loaded with SSIS (Chapter 2).
2. An **OLAP cube**, `FuzzyFactory`, on SSAS Multidimensional, with pre-computed business measures and ratios (Chapter 3).
3. An **analysis layer** for 10 management questions, answered with 3 tools on the same cube: MDX, Excel PivotTables and Power BI (Chapter 4).
4. **Data mining** in Python, to support decisions that OLAP reports cannot answer (Chapter 5).

![Architecture](../images/C2_01_etl_flow.png)

*Figure 1.1. Data flow from the dataset to the warehouse, the cube and the analysis tools.*

## 1.3. Data description

The project has **one dataset: a flat file in which each row is one website session** (472,871 rows, 19/03/2012 → 19/03/2015, 1,096 consecutive days), compiled from the Maven Fuzzy Factory data published by Maven Analytics.

| File | Columns | Content |
|---|---|---|
| `FuzzyFactory_Raw.csv` | 43 | The session as recorded: visitor, time, channel, device, landing page, pages and funnel steps reached, and the order if there was one. Sessions without an order have empty order columns |
| `FuzzyFactory_Clean.csv` | 59 | The same sessions after cleaning (section 1.3.1). This is the only input of the SSIS package (Chapter 2) |

### 1.3.1. Cleaning

The script `3_SSIS/prep/clean_dataset.py` turns the raw file into the clean file:

| Issue in the raw file | Treatment |
|---|---|
| Sessions without an order: order, product, revenue and refund columns are empty | Amounts and counts = 0, product = `No Order`, order mix key = 0. Every session stays in the data so that conversion and bounce rates are computed on all visits |
| Orders without a cross-sell item, orders without a refund | Cross-sell product = `None`, cross-sell revenue and refund columns = 0 |
| `AdContent` holds the text `NULL` for organic and direct visits (no ad) | Replaced by `none` |
| Only the session timestamp `created_at` | Split into date key (`yyyymmdd`), day, month, quarter, year, weekday, weekend flag and week start |
| No session counter, bounce flag, order flag or product-mix name | Added: `SessionCount = 1`, `IsBounce` (1 page viewed), `IsOrder`, `MixName` |

The only empty cell left in the clean file is `LaunchDate` for sessions without an order (no product). The script checks the totals below before writing the file and stops if any of them is wrong.

**Data quality checks on the clean file:**
- `SessionID` is unique: one row per session.
- Every session has at least 1 pageview (1 to 7, 2.51 on average).
- A session has at most 1 order. An order has 1 or 2 items, and primary plus cross-sell revenue always equals the order revenue.
- A refund always covers the whole item; there are no partial refunds.
- 2015 has only 2.5 months, so every comparison by year that includes 2015 needs a note.

**Reconciliation totals** used throughout the project (ETL, cube, MDX, Excel, Power BI and Python must all return these numbers):

| Measure | Value | Measure | Value |
|---|---|---|---|
| Sessions | 472,871 | Revenue (USD) | 1,938,509.75 |
| Pageviews | 1,188,124 | Cost of goods (USD) | 722,370.25 |
| Bounce sessions | 211,640 (44.8%) | Refunded items / amount | 1,731 / 85,338.69 |
| Orders | 32,313 | Conversion rate | 6.83% |
| Items sold | 40,025 | Days | 1,096 |

## 1.4. Business rule: channel grouping

Each session belongs to exactly one of 9 campaigns, organised in a 3-level channel **Channel Group → Source → Campaign**:

| Channel Group | Source | Campaign | Meaning |
|---|---|---|---|
| Paid Search | gsearch / bsearch | brand / nonbrand | Search engine ads |
| Paid Social | socialbook | pilot / desktop_targeted | Social media ads |
| Organic Search | gsearch / bsearch | organic | Visitor found the site through a search engine, without an ad |
| Direct Type-in | direct | direct | Visitor typed the address |

This gives 4 channel groups, 6 sources and 9 campaigns in a strict hierarchy (each campaign belongs to exactly one source, each source to exactly one group). gsearch and bsearch appear both as paid and as organic sources. The `AdContent` column (the ad creative) is always 1:1 with the campaign, so it is kept as an attribute of Campaign rather than a separate level.

## 1.5. Data model

The warehouse uses a **snowflake schema** with **a single fact table, `Fact_Session`**. Each row is one session, so one fact table answers marketing questions (traffic, channel, landing page), behaviour questions (bounce, purchase funnel) and sales questions (orders, revenue, refunds).

- **Measures:** sessions, pageviews, bounces, 5 funnel flags (Products page → product page → cart → shipping → billing), orders, items, revenue, cost of goods, primary and cross-sell revenue, refunded items and refund amount.
- **Dimensions:** Date, Channel (3-table snowflake), Device, Visitor Type, Landing Page, Order Mix (snowflake: primary product × cross-sell product → Product).
- **Ratios** (Conversion Rate, Bounce Rate, AOV, Gross Margin %…) are not stored in the fact table. The cube computes them as total/total so they stay correct at every level of aggregation.

![Snowflake](../images/C1_02_snowflake_schema.png)

*Figure 1.2. Snowflake schema of the FuzzyFactoryDW warehouse. Table details are in Chapter 3.*

## 1.6. The 10 analysis questions

Each question supports a specific management decision and has been checked to be answerable from the data.

| # | Question | Decision supported |
|---|---|---|
| Q1 | How do traffic, orders, conversion rate and revenue grow by Year → Quarter → Month? Which month is the seasonal peak? | Assess growth, prepare stock and budget for the holiday season |
| Q2 | Which channel performs best when drilling Channel Group → Source → Campaign? | Reallocate the ad budget, stop weak campaigns |
| Q3 | For the largest channel (gsearch nonbrand), how does the conversion gap between desktop and mobile change by quarter? | Set separate bids by device |
| Q4 | Within the same channel, device and period, which landing page wins each A/B test? | Choose the official landing page |
| Q5 | Where does the purchase funnel lose the most visitors, and how do desktop and mobile differ? | Prioritise fixing the weakest step |
| Q6 | Which primary product drives revenue, gross profit and gross margin? | Manage the product range, push high-margin products |
| Q7 | How does each product's refund rate move by quarter? Which quarters are abnormal? | Quality control, supplier follow-up |
| Q8 | Which channels do returning visitors come from, and how much better do they convert than new visitors? | Stop paying for ads to existing customers, measure brand value |
| Q9 | Is the business becoming less dependent on paid ads? | Assess brand health, plan the ad budget |
| Q10 | How does cross-selling change the order value? Which primary product pulls which cross-sell product? | Cross-sell strategy, choose product pairs to suggest |

## 1.7. Tools and environment

| Component | Tool |
|---|---|
| Database, warehouse | SQL Server 2022, SSMS 22 |
| ETL | SSIS in Visual Studio 2026 (dataset cleaning: Python, pandas) |
| OLAP | SQL Server Analysis Services (Multidimensional), MDX |
| Reporting | Excel 365 (PivotTable connected to the cube), Power BI Desktop (Live connection to the cube) |
| Data mining | Python 3, pandas, scikit-learn, SciPy, matplotlib |
| Source control | GitHub (shared team repository) |

## 1.8. Team roles

| Member | Responsibilities |
|---|---|
| Khải Hưng | Warehouse design, SSIS, SSAS cube, MDX (Chapters 2 and 3, and the MDX part of Chapter 4) |
| Phạm Minh Quân | Reference answers for cube validation, Excel PivotTables, Power BI, data mining, report assembly (Chapters 1, 4, 5 and 6) |
