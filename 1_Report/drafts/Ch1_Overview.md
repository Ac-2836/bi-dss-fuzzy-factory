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

*Figure 1.1. Data flow from the raw CSV files to the warehouse, the cube and the analysis tools.*

## 1.3. Data description

The data is the **Maven Fuzzy Factory** dataset from Maven Analytics: 6 transaction tables in CSV format covering 3 years (19/03/2012 → 19/03/2015, 1,096 consecutive days).

| Table | Rows | Content | Main columns |
|---|---|---|---|
| website_sessions | 472,871 | One row per website visit | website_session_id, created_at, user_id, is_repeat_session, utm_source, utm_campaign, utm_content, device_type, http_referer |
| website_pageviews | 1,188,124 | One row per page viewed in a session | website_pageview_id, website_session_id, pageview_url |
| orders | 32,313 | One row per order | order_id, website_session_id, primary_product_id, items_purchased, price_usd, cogs_usd |
| order_items | 40,025 | One row per item in an order | order_item_id, order_id, product_id, is_primary_item, price_usd, cogs_usd |
| order_item_refunds | 1,731 | One row per refunded item | order_item_refund_id, order_item_id, refund_amount_usd |
| products | 4 | Product catalogue | product_id, product_name, created_at |

**Data quality checks:**
- No duplicate primary keys in any of the 6 tables. Every foreign key matches 100% (each order has exactly 1 session, each item has exactly 1 order).
- Every session has at least 1 pageview (1 to 7, 2.51 on average).
- A session has at most 1 order. An order has 1 or 2 items, and the item prices always add up to the order price.
- A refund always covers the whole item; there are no partial refunds.
- Two things to handle when loading: `website_sessions.csv` writes empty values as the text `NULL`, and `website_pageviews.csv` wraps timestamps in double quotes.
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

The raw data has no "channel" column. The team builds a 3-level channel **Channel Group → Source → Campaign** from `utm_source` and `http_referer`:

| Condition | Channel Group | Source | Campaign |
|---|---|---|---|
| `utm_source` is gsearch or bsearch | Paid Search | gsearch / bsearch | brand / nonbrand |
| `utm_source` is socialbook | Paid Social | socialbook | pilot / desktop_targeted |
| No `utm_source` but an `http_referer` | Organic Search | gsearch / bsearch (from the referer) | organic |
| Neither | Direct Type-in | direct | direct |

This gives 4 channel groups, 6 sources and 9 campaigns in a strict hierarchy (each campaign belongs to exactly one source, each source to exactly one group). The `utm_content` column (the ad creative) is always 1:1 with the campaign, so it is kept as an attribute of Campaign rather than a separate level.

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
| ETL | Python (pandas) to prepare a flat file, SSIS in Visual Studio 2026 |
| OLAP | SQL Server Analysis Services (Multidimensional), MDX |
| Reporting | Excel 365 (PivotTable connected to the cube), Power BI Desktop (Live connection to the cube) |
| Data mining | Python 3, pandas, scikit-learn, statsmodels, matplotlib |
| Source control | GitHub (shared team repository) |

## 1.8. Team roles

| Member | Responsibilities |
|---|---|
| Khải Hưng | Warehouse design, SSIS, SSAS cube, MDX (Chapters 2 and 3, and the MDX part of Chapter 4) |
| Phạm Minh Quân | Reference answers for cube validation, Excel PivotTables, Power BI, data mining, report assembly (Chapters 1, 4, 5 and 6) |
