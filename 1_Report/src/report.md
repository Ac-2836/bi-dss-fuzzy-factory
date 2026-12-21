# CHAPTER 1. PROBLEM AND DATA OVERVIEW


## 1.1. Business context

Maven Fuzzy Factory is an online store selling teddy bears. Its website opened in March 2012. The store started with a single product and then launched three more:

Table: Products of Maven Fuzzy Factory
| Product | Launch date | Price (USD) | Cost of goods (USD) |
|---|---|---|---|
| The Original Mr. Fuzzy | 19/03/2012 | 49.99 | 19.49 |
| The Forever Love Bear | 06/01/2013 | 59.99 | 22.49 |
| The Birthday Sugar Panda | 12/12/2013 | 45.99 | 14.49 |
| The Hudson River Mini Bear | 05/02/2014 | 29.99 | 9.49 |

Almost all customers reach the website through search engine ads (gsearch, bsearch) and social media (socialbook). From September 2013, customers can add a second product to the same order (cross-sell).

Management has to make marketing decisions all the time: which channel deserves the ad budget, how bids should differ between desktop and mobile, which landing page to keep after each A/B test, which product to push, and whether cross-selling raises the order value. Before this project, every question needed its own manual query on the raw session data, and the same measure (for example the conversion rate) could be computed differently from one report to the next.

## 1.2. Goals of the decision support system

The project builds a BI system with 4 layers:

1. A **data warehouse**, `FuzzyFactoryDW`, on SQL Server, loaded with SSIS (Chapter 2).
2. An **OLAP cube**, `FuzzyFactory`, on SSAS Multidimensional, with pre-computed business measures and ratios (Chapter 3).
3. An **analysis layer** for 10 management questions, answered with 4 tools on the same cube: the SSAS Cube Browser, MDX, Excel PivotTables and Power BI (Chapter 4).
4. **Data mining** in Python, to support decisions that OLAP reports cannot answer (Chapter 5).

![Architecture](../images/C2_01_etl_flow.png)

*Figure 1.1. Data flow from the dataset to the warehouse, the cube and the analysis tools.*

## 1.3. Data description

The project has **one dataset: a flat file in which each row is one website session** (472,871 rows, 19/03/2012 → 19/03/2015, 1,096 consecutive days), compiled from the Maven Fuzzy Factory data published by Maven Analytics [1].

Table: Raw and clean dataset files
| File | Columns | Content |
|---|---|---|
| `FuzzyFactory_Raw.csv` | 43 | The session as recorded: visitor, time, channel, device, landing page, pages and funnel steps reached, and the order if there was one. Sessions without an order have empty order columns |
| `FuzzyFactory_Clean.csv` | 59 | The same sessions after cleaning (section 1.3.1). This is the only input of the SSIS package (Chapter 2) |

### 1.3.1. Cleaning

The script `3_SSIS/prep/clean_dataset.py` turns the raw file into the clean file:

Table: Cleaning rules applied by clean_dataset.py
| Issue in the raw file | Treatment |
|---|---|
| Sessions without an order: order, product, revenue and refund columns are empty | Amounts and counts = 0, product = `No Order`, order mix key = 0. Every session stays in the data so that conversion and bounce rates are computed on all visits |
| Orders without a cross-sell item, orders without a refund | Cross-sell product = `None`, cross-sell revenue and refund columns = 0 |
| `AdContent` holds the text `NULL` for organic and direct visits (no ad) | Replaced by `none` |
| Only the session timestamp `created_at` | Replaced by 13 date columns: `DateKey` (`yyyymmdd`), `FullDate`, `DayOfMonth`, `Month`, `MonthName`, `MonthLabel`, `Quarter`, `QuarterLabel`, `Year`, `DayOfWeek`, `DayName`, `IsWeekend`, `WeekStart` |
| No session counter, bounce flag, order flag or product-mix name | Added 4 columns: `SessionCount` (always 1), `IsBounce` (1 if only 1 page was viewed), `IsOrder` (1 if the session placed an order), `MixName` (primary product + cross-sell product) |

In total the script removes 1 column (`created_at`) and adds the 17 columns above, so the clean file has 43 − 1 + 17 = 59 columns; no other column is created or renamed. The only empty cell left in the clean file is `LaunchDate` for sessions without an order (no product). The script checks the totals below before writing the file and stops if any of them is wrong.

**Data quality checks on the clean file:**
- `SessionID` is unique: one row per session.
- Every session has at least 1 pageview (1 to 7, 2.51 on average).
- A session has at most 1 order. An order has 1 or 2 items, and primary plus cross-sell revenue always equals the order revenue.
- A refund always covers the whole item; there are no partial refunds.
- 2015 has only 2.5 months, so every comparison by year that includes 2015 needs a note.

**Reconciliation totals** used throughout the project (ETL, cube, MDX, Excel, Power BI and Python must all return these numbers):

Table: Reconciliation totals
| Measure | Value | Measure | Value |
|---|---|---|---|
| Sessions | 472,871 | Revenue (USD) | 1,938,509.75 |
| Pageviews | 1,188,124 | Cost of goods (USD) | 722,370.25 |
| Bounce sessions | 211,640 (44.8%) | Refunded items / amount | 1,731 / 85,338.69 |
| Orders | 32,313 | Conversion rate | 6.83% |
| Items sold | 40,025 | Days | 1,096 |

## 1.4. Business rule: channel grouping

Each session belongs to exactly one of 9 campaigns, organised in a 3-level channel **Channel Group → Source → Campaign**:

Table: Channel grouping rule
| Channel Group | Source | Campaign | Meaning |
|---|---|---|---|
| Paid Search | gsearch / bsearch | brand / nonbrand | Search engine ads |
| Paid Social | socialbook | pilot / desktop_targeted | Social media ads |
| Organic Search | gsearch / bsearch | organic | Visitor found the site through a search engine, without an ad |
| Direct Type-in | direct | direct | Visitor typed the address |

This gives 4 channel groups, 6 sources and 9 campaigns in a strict hierarchy (each campaign belongs to exactly one source, each source to exactly one group). gsearch and bsearch appear both as paid and as organic sources. The `AdContent` column (the ad creative) is always 1:1 with the campaign, so it is kept as an attribute of Campaign rather than a separate level.

## 1.5. Data model

The warehouse uses a **snowflake schema** [7] with **a single fact table, `Fact_Session`**. Each row is one session, so one fact table answers marketing questions (traffic, channel, landing page), behaviour questions (bounce, purchase funnel) and sales questions (orders, revenue, refunds).

- **Measures:** sessions, pageviews, bounces, 5 funnel flags (Products page → product page → cart → shipping → billing), orders, items, revenue, cost of goods, primary and cross-sell revenue, refunded items and refund amount.
- **Dimensions:** Date, Channel (3-table snowflake), Device, Visitor Type, Landing Page, Order Mix (snowflake: primary product × cross-sell product → Product).
- **Ratios** (Conversion Rate, Bounce Rate, AOV, Gross Margin %…) are not stored in the fact table. The cube computes them as total/total so they stay correct at every level of aggregation.

![Snowflake](../images/C1_02_snowflake_schema.png)

*Figure 1.2. Snowflake schema of the FuzzyFactoryDW warehouse. Table details are in Chapter 3.*

## 1.6. The 10 analysis questions

Each question supports a specific management decision and has been checked to be answerable from the data.

Table: The 10 analysis questions and the decisions they support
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

Table: Tools and environment
| Component | Tool |
|---|---|
| Database, warehouse | SQL Server 2022, SSMS 22 |
| ETL | SSIS in Visual Studio 2026 (dataset cleaning: Python, pandas) |
| OLAP | SQL Server Analysis Services (Multidimensional), Cube Browser in Visual Studio, MDX |
| Reporting | Excel 365 (PivotTable connected to the cube), Power BI Desktop (Live connection to the cube) |
| Data mining | Python 3, pandas, scikit-learn, SciPy, matplotlib |
| Source control | GitHub (shared team repository) |

## 1.8. Team roles

Table: Team roles
| Member | Responsibilities |
|---|---|
| Nguyễn Trần Khải Hưng | Warehouse design, SSIS, SSAS cube, MDX (Chapters 2 and 3, and the MDX part of Chapter 4) |
| Phạm Minh Quân | Reference answers for cube validation, Excel PivotTables, Power BI, data mining, report assembly (Chapters 1, 4, 5 and 6) |

# CHAPTER 2. SELECTING AND LOADING DATA INTO THE WAREHOUSE WITH SSIS


## 2.1. ETL principles

The team follows the lecturer's ETL requirements:

1. **SSIS does as little processing as possible.** The input dataset is already flat and clean, so the package only reads the file, splits it into tables and loads them into the warehouse. There is no transformation step in the package.
2. **No staging tables** and **no drop/create of tables inside the package.** The warehouse is created **once** with the script `3_SSIS/sql/02_create_all.sql`, run in SSMS. The package never creates or drops a table. Its first task only deletes the old **data** (`DELETE` statements) so that it can be run again and again.
3. **No Lookup.** The package only uses the components from the lab sessions: **Flat File Source, Multicast, Sort, OLE DB Destination**.

The package is the second step of the data flow in Figure 1.1: it sits between the clean dataset and the warehouse. It is built with SQL Server Integration Services [2].

## 2.2. The dataset

The input of the project is **a single flat file**, `FuzzyFactory_Clean.csv` (section 1.3), compiled from the Maven Fuzzy Factory online sales data (a teddy bear store, 19/03/2012 → 19/03/2015).

Table: Properties of the input dataset
| Property | Value |
|---|---|
| Rows | 472,871; each row is **1 session** (1 website visit) |
| Columns | 59: the first 26 are the session's keys and measures, the other 33 are descriptive attributes |
| Format | CSV, UTF-8, comma-separated, header row, decimal point, dates as `yyyy-mm-dd` |
| Empty cells | Only `LaunchDate` for sessions without an order (no product attached) |

The team chose **the session as the grain** (table `Fact_Session`) so that both marketing (channel, landing page, device) and the conversion funnel can be analysed, rather than sales alone as with an order grain. 93% of sessions do not buy anything, and these are exactly the sessions that show where visitors leave.

## 2.3. Column meanings

### 2.3.1. Session keys and measures (first 26 columns)

Table: Session keys and measures (first 26 columns)
| Column | Meaning |
|---|---|
| SessionID, UserID | Session id, visitor id |
| DateKey | Date of the session, as `yyyymmdd` |
| CampaignKey, DeviceKey, VisitorTypeKey, LandingPageKey, OrderMixKey | Keys of the ad campaign, device, new/returning visitor, landing page and product mix of the order |
| SessionCount | Always 1, used to count sessions |
| PageviewCount | Number of pages viewed in the session |
| IsBounce | 1 if the session viewed only 1 page and left |
| ReachedProducts … ReachedBilling | 5 funnel flags: 1 if the session reached that step (section 2.3.3) |
| IsOrder, ItemsPurchased | 1 if the session placed an order; number of items in the order (0, 1 or 2) |
| Revenue, COGS | Revenue and cost of goods of the order, **0 if there is no order** |
| PrimaryRevenue, CrossSellRevenue | Revenue split into the primary item and the cross-sell item |
| RefundItems, PrimaryRefundItems, CrossSellRefundItems, RefundAmount | Refunded items (total and by role), refunded amount |

Sessions without a purchase still have a full row: the money columns are 0 and `OrderMixKey = 0` (No Order). Totals are therefore never NULL, and every session is counted when computing the conversion rate.

### 2.3.2. Traffic channel

The channel columns follow the business rule of section 1.4 (Table 1.5): each session belongs to exactly one of 9 campaigns, in a 3-level hierarchy **channel group → source → campaign**. There are 4 channel groups, 6 sources and 9 campaigns. The `AdContent` column is the ad creative (for example `g_ad_1`). It is 1:1 with the campaign, so it is an attribute of Campaign rather than a separate level. `gsearch` appears under both Paid Search and Organic Search, so these are 2 different sources.

### 2.3.3. Funnel flags

Table: Funnel flags
| Column | = 1 if the session viewed |
|---|---|
| ReachedProducts | `/products` |
| ReachedProductPage | 1 of the 4 product pages |
| ReachedCart | `/cart` |
| ReachedShipping | `/shipping` |
| ReachedBilling | `/billing` or `/billing-2` |

### 2.3.4. Order Mix

Each order has at most 2 items: 1 primary item and at most 1 cross-sell item. `OrderMixKey = primary product × 10 + cross-sell product` (for example `14` = Mr. Fuzzy + Mini Bear, `0` = no order). The columns `ProductName`, `CrossSellProductName` and `MixName` hold the primary item name, the cross-sell item name and the name of the whole combination. This lets the cube analyse both primary and cross-sell products while keeping a single fact table.

### 2.3.5. Condition for Sort to build correct dimension tables

In the dataset, each dimension key value always comes with exactly **1 set of attributes** (for example `DeviceKey = 2` is always `mobile`). The team checked this for all 9 keys. It is what allows the package to build each dimension table with **a Sort that removes duplicates by key**: if one key had 2 different sets of attributes, Sort would keep an arbitrary row and the data would be wrong.

## 2.4. Creating the warehouse

The `FuzzyFactoryDW` warehouse has 10 tables and 9 foreign keys, created **once** with `3_SSIS/sql/02_create_all.sql` in SSMS. Dimension primary keys do not use IDENTITY, because the keys already exist in the dataset. Every measure column is `INT` or `DECIMAL(10,2)` (no TINYINT: SSAS inherits the data type and would overflow when summing).

Table: Tables of the FuzzyFactoryDW warehouse
| Table | Primary key | Foreign key | Rows |
|---|---|---|---|
| Dim_ChannelGroup | ChannelGroupKey | | 4 |
| Dim_Source | SourceKey | ChannelGroupKey | 6 |
| Dim_Campaign | CampaignKey | SourceKey | 9 |
| Dim_Date | DateKey (yyyymmdd) | | 1,096 |
| Dim_Device | DeviceKey | | 2 |
| Dim_VisitorType | VisitorTypeKey | | 2 |
| Dim_LandingPage | LandingPageKey | | 6 |
| Dim_Product | ProductKey | | 5 |
| Dim_OrderMix | OrderMixKey | PrimaryProductKey → Dim_Product | 17 |
| Fact_Session | SessionID | DateKey, CampaignKey, DeviceKey, VisitorTypeKey, LandingPageKey, OrderMixKey | 472,871 |

The relationships between the tables are drawn in Figure 3.1 (Chapter 3).

## 2.5. SSIS package `Load_FuzzyFactoryDW.dtsx`

Project: `3_SSIS/FuzzyFactory_SSIS/` (open `FuzzyFactory_SSIS.slnx`), Target Server Version SQL Server 2022.

### 2.5.1. Connection managers

Table: Connection managers of the package
| Name | Type | Configuration |
|---|---|---|
| `FF_Clean` | Flat File | The dataset file `FuzzyFactory_Clean.csv`. Delimited, comma, header row. **Locale = English (United States)** so that decimal points are read correctly on a machine with Vietnamese regional settings. Column types: keys and flags `DT_I4`, money `DT_NUMERIC(10,2)`, dates `DT_DBDATE`, text `DT_STR` |
| `OLEDB_FuzzyFactoryDW` | OLE DB | Microsoft OLE DB Driver for SQL Server, `localhost`, database `FuzzyFactoryDW`, Windows Authentication |

The file path of `FF_Clean` is absolute and must be changed when the package runs on another machine.

![Flat File Connection](../images/C2_03_flatfile_connection.png)

*Figure 2.2. Flat File Connection `FF_Clean`: General page (Locale English (United States), header row) and Advanced page (data type of each column).*

### 2.5.2. Control Flow

The Control Flow has 1 Execute SQL Task and 4 Data Flow Tasks, connected by Success constraints:

```
CLEAR TABLES → LOAD DIM LEVEL 1 → LOAD DIM LEVEL 2 → LOAD DIM LEVEL 3 → LOAD FACT
```

**CLEAR TABLES** is an Execute SQL Task that runs `DELETE FROM` on the 10 tables. Child tables are cleared before parent tables (Fact_Session, then Dim_Campaign, Dim_Source, Dim_OrderMix, and finally the other dimensions) so that no foreign key is violated. It only deletes data; it neither drops nor recreates tables, so the warehouse keeps the structure created once by `02_create_all.sql`. Thanks to this task the package gives the same result however many times it runs. Without it, the second run would fail with duplicate primary keys.

The load is split into 4 Data Flows because the warehouse has foreign keys: a parent table must be filled before its children. Level 1 holds the dimensions that depend on no other table, Level 2 holds Dim_Source (needs Dim_ChannelGroup) and Dim_OrderMix (needs Dim_Product), Level 3 is Dim_Campaign (needs Dim_Source), and Fact_Session comes last (needs every dimension).

![Control Flow](../images/C2_04_control_flow.png)

*Figure 2.3. Control Flow of the package after a run: all 5 tasks are green.*

### 2.5.3. Data Flows

All 4 Data Flows read the flat file through `FF_Clean`:

Table: Structure of the 4 Data Flows
| Data Flow | Structure | Sort branch → target table |
|---|---|---|
| LOAD DIM LEVEL 1 | Flat File Source → **Multicast** → 6 **Sort** branches | DateKey → Dim_Date · DeviceKey → Dim_Device · VisitorTypeKey → Dim_VisitorType · LandingPageKey → Dim_LandingPage · ChannelGroupKey → Dim_ChannelGroup · PrimaryProductKey → Dim_Product |
| LOAD DIM LEVEL 2 | Flat File Source → **Multicast** → 2 **Sort** branches | SourceKey → Dim_Source · OrderMixKey → Dim_OrderMix |
| LOAD DIM LEVEL 3 | Flat File Source → **Sort** | CampaignKey → Dim_Campaign |
| LOAD FACT | Flat File Source → OLE DB Destination | First 26 columns → Fact_Session |

Role of each component:

- **Flat File Source** reads 472,871 rows. *Retain null values* is on in the Flat File Source of every Data Flow, to keep the empty `LaunchDate` of the No Order row instead of turning it into a default value.
- **Multicast** copies the data flow into several identical branches, one per dimension table, so the file is read only once for all 6 tables.
- **Sort** sorts by the dimension key with **Remove rows with duplicate sort values** ticked. 472,871 rows go in and one row per key comes out (for example 1,096 dates, 2 devices). Only the target table's columns are set to *Pass Through*, so Sort uses less memory. This is how dimension tables are built from a flat file **without staging tables and without Lookup**.
- **OLE DB Destination** uses *Table or view – fast load* with *Check constraints* ticked, so SQL Server checks foreign keys during the load. In the Dim_Product branch, column `PrimaryProductKey` is mapped to `ProductKey`.

![Data Flow LOAD DIM LEVEL 1](../images/C2_05_dft_dim_level1.png)

*Figure 2.4. Data Flow LOAD DIM LEVEL 1 during a run: 472,871 rows go through Multicast, and each Sort branch outputs exactly the number of rows of its dimension (5, 4, 6, 2, 2, 1,096).*

![Sort editor](../images/C2_06_sort_editor.png)

*Figure 2.5. Sort Transformation settings (sort key, Remove rows with duplicate sort values).*

![Data Flow LEVEL 2, LEVEL 3, FACT](../images/C2_07_dft_level2_3_fact.png)

*Figure 2.6. Data Flows LOAD DIM LEVEL 2, LEVEL 3 and LOAD FACT.*

## 2.6. Running the package and checking the result

Order of steps to build the warehouse on a new machine:

1. SSMS: create database `FuzzyFactoryDW` and run `02_create_all.sql` (10 empty tables).
2. Open the SSIS project in Visual Studio, point `FF_Clean` to the dataset file on that machine, and click **Start**.
3. SSMS: run `3_SSIS/sql/03_checks.sql`.

Result: the package reports *Package execution completed with success*, and CLEAR TABLES and all 4 Data Flows are green. The output log shows `Fact_Session wrote 472871 rows`.

`03_checks.sql` compares the warehouse with reconciliation totals computed independently on the dataset. The result is **22/22 PASS**, and no foreign key is left untrusted:

Table: Main results of 03_checks.sql
| Measure | Value in the warehouse | Result |
|---|---|---|
| Sessions | 472,871 | PASS |
| Pageviews | 1,188,124 | PASS |
| Bounce sessions | 211,640 | PASS |
| Orders | 32,313 | PASS |
| Items | 40,025 | PASS |
| Revenue | 1,938,509.75 | PASS |
| COGS | 722,370.25 | PASS |
| Refund items / amount | 1,731 / 85,338.69 | PASS |
| Days | 1,096 | PASS |
| ChannelGroup / Source / Campaign | 4 / 6 / 9 | PASS |
| OrderMix / Product | 17 / 5 | PASS |
| Device / VisitorType / LandingPage | 2 / 2 / 6 | PASS |
| Overall conversion | 6.83% | PASS |

![03_checks](../images/C2_08_checks.png)

*Figure 2.7. Result of `03_checks.sql` in SSMS: 22/22 PASS.*

## 2.7. Discussion

- Because the dataset is already flat and clean, the package is very compact: it only reads the file, splits it into branches, removes duplicates and writes the tables, with no transformation step.
- The trade-off is that each Sort branch reads all 472,871 rows to build dimension tables of only a few rows. With much larger data, separate dimension files would be better than a single flat file.
- Each run deletes the old data and reloads everything (full reload). With 472,871 rows a run takes about 30 seconds. Incremental loading is outside the scope of the project.

# CHAPTER 3. SNOWFLAKE SCHEMA AND BUILDING THE CUBE


## 3.1. Snowflake schema

The warehouse has **one fact table**, `Fact_Session` (one row per session), and 9 dimension tables. Two branches are normalised into a snowflake because they are strict hierarchies (each child has exactly one parent):

- **Channel:** `Dim_Campaign → Dim_Source → Dim_ChannelGroup` (9 → 6 → 4). Source names repeat across branches (paid gsearch and organic gsearch are 2 different rows), so each level has its own key.
- **Product:** `Dim_OrderMix → Dim_Product` (17 → 5). Order Mix keeps the cross-sell product of every order without a second fact table.

The other four dimensions are flat: `Dim_Date`, `Dim_Device`, `Dim_VisitorType`, `Dim_LandingPage`.

![Snowflake](../images/C3_01_snowflake.png)

*Figure 3.1. Snowflake schema of the FuzzyFactoryDW warehouse (arrows go from foreign key to primary key).*

## 3.2. SSAS project

Analysis Services **Multidimensional** project [3]: `4_SSAS/FuzzyFactory_SSAS/` (open `FuzzyFactory_SSAS.slnx`). Deployed to `localhost`, database `FuzzyFactory_SSAS`, cube `FuzzyFactory`.

### 3.2.1. Data Source and Data Source View

- **Data Source `FuzzyFactoryDW`:** provider Microsoft OLE DB Driver for SQL Server (MSOLEDBSQL), `localhost`, Windows Authentication. Impersonation: **Use the service account**. The SSAS service account (`NT Service\MSSQLServerOLAPService`) has a login and the `db_datareader` role on `FuzzyFactoryDW`, so that Process can read the data.
- **Data Source View `FuzzyFactoryDW`:** 10 tables and 9 relationships, matching the foreign keys of the warehouse: 6 from Fact_Session to the dimensions, plus 3 snowflake relationships (Campaign → Source, Source → ChannelGroup, OrderMix → Product).

### 3.2.2. Dimensions

Table: Dimensions of the cube
| Dimension | Source tables | Attributes | Hierarchy |
|---|---|---|---|
| Date | Dim_Date | Date (key DateKey, name FullDate), Month, Quarter, Year, Month Name, Day Of Week, Week Start | **Calendar**: Year → Quarter → Month → Date |
| Channel | Dim_Campaign + Dim_Source + Dim_ChannelGroup | Campaign (key), Ad Content, Source, Channel Group | **Channel Hierarchy**: Channel Group → Source → Campaign |
| Device | Dim_Device | Device Type | |
| Visitor Type | Dim_VisitorType | Visitor Type | |
| Landing Page | Dim_LandingPage | Landing Url (key), Page Type | **Landing**: Page Type → Landing Url |
| Order Mix | Dim_OrderMix + Dim_Product | Order Mix (key), Primary Product, Cross Sell Product | **Product Mix**: Primary Product → Cross Sell Product |

Key configuration points:

- **KeyColumns is the key and NameColumn is the name** for Source and Campaign. The names `brand` and `nonbrand` exist under both gsearch and bsearch, and `gsearch` exists under both Paid Search and Organic Search. If names were used as keys, SSAS would wrongly merge members with the same name.
- **Attribute Relationships** follow the hierarchies: Date → Month → Quarter → Year, Campaign → Source → Channel Group. They are **Rigid** because historical data does not change. Correct relationships make the hierarchies *natural hierarchies* and let SSAS build efficient aggregations.
- Attributes are ordered by key (`OrderBy = Key`) so that months and quarters appear in time order.

![Dimension Channel](../images/C3_03_dim_channel_hierarchy.png)

*Figure 3.2. Dimension Channel: hierarchy Channel Group → Source → Campaign over the three snowflake tables.*

![Attribute Relationships](../images/C3_04_dim_channel_attr_rel.png)

*Figure 3.3. Attribute Relationships of the Channel dimension.*

### 3.2.3. Cube and measures

The `FuzzyFactory` cube has 6 dimensions and 2 measure groups, both built on `Fact_Session`:

- **Fact Session:** 18 additive (Sum) measures: Session Count, Pageview Count, Is Bounce, Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order, Items Purchased, Revenue, COGS, Primary Revenue, Cross Sell Revenue, Refund Items, Primary Refund Items, Cross Sell Refund Items, Refund Amount.
- **Fact Session Users:** 1 **Distinct Count** measure, `Unique Users`, on column UserID. As SSAS recommends, the Distinct Count measure has its own measure group, because sharing one would make the partition larger and processing slower.

Every dimension joins the fact table at key level (Regular relationship). Storage mode is MOLAP.

![Cube Structure](../images/C3_02_cube_structure.png)

*Figure 3.4. Cube Structure: measure group Fact Session, 6 dimensions and the Data Source View.*

### 3.2.4. Calculated members

By team decision, **every ratio is a calculated member computed as total divided by total**; a ratio column is never averaged or summed. For example, a quarter's conversion rate is the quarter's total orders divided by its total sessions, not the average of daily rates. Divisions use `IIF(... = 0, NULL, ...)` to avoid division by zero.

Table: Calculated members of the cube
| Calculated member | Formula | Format |
|---|---|---|
| Conversion Rate | Is Order / Session Count | Percent |
| Bounce Rate | Is Bounce / Session Count | Percent |
| Pages per Session | Pageview Count / Session Count | #,##0.00 |
| Revenue per Session | Revenue / Session Count | Currency |
| AOV | Revenue / Is Order | Currency |
| Gross Profit | Revenue − COGS | Currency |
| Gross Margin % | (Revenue − COGS) / Revenue | Percent |
| Items per Order | Items Purchased / Is Order | #,##0.00 |
| Cross-sell Rate | (Items Purchased − Is Order) / Is Order | Percent |
| Refund Rate | Refund Items / Items Purchased | Percent |
| Primary Refund Rate | Primary Refund Items / Is Order | Percent |
| Session Share | Session Count / (Session Count, [Channel].[Channel Hierarchy].[All]) | Percent |
| Step: Products Rate … Step: Order Rate | Rate of moving from one funnel step to the next (6 measures) | Percent |

The full script is in `4_SSAS/mdx/00_calculations.mdx`.

![Calculations](../images/C3_06_calculations.png)

*Figure 3.5. Calculations tab: calculated member Conversion Rate.*

## 3.3. Deploy, Process and validation

Clicking **Start** in Visual Studio builds, deploys and runs a Process Full on database `FuzzyFactory_SSAS`. Result: *Deployment Completed Successfully*, 0 errors, 0 warnings.

![Deploy](../images/C3_05_deploy.png)

*Figure 3.6. Cube deployed and processed successfully.*

After processing, the team compared the cube totals with the warehouse reconciliation totals:

Table: Cube totals compared with the reconciliation totals
| Measure | Cube | Expected |
|---|---|---|
| Session Count | 472,871 | 472,871 |
| Pageview Count | 1,188,124 | 1,188,124 |
| Is Bounce | 211,640 | 211,640 |
| Is Order | 32,313 | 32,313 |
| Items Purchased | 40,025 | 40,025 |
| Revenue | 1,938,509.75 | 1,938,509.75 |
| COGS | 722,370.25 | 722,370.25 |
| Refund Items / Refund Amount | 1,731 / 85,338.69 | 1,731 / 85,338.69 |
| Conversion Rate | 6.83% | 6.83% |

In addition, the MDX results of all 10 questions (Chapter 4) were compared with **reference answers** computed independently with pandas (`4_SSAS/mdx/expected/`), without going through SSIS or SSAS: **10/10 questions match**. Both the ETL and the cube therefore return correct numbers.

# CHAPTER 4. ANALYSING THE 10 QUESTIONS

## 4.1. Approach

All 10 questions are answered on **the same `FuzzyFactory` cube** with four tools, so the numbers can be compared across tools:

Table: Tools used to answer the 10 questions
| Tool | Role in the analysis | File |
|---|---|---|
| SSAS Cube Browser (Visual Studio) | Manual analysis directly on the deployed cube: drag dimensions and measures, filter, read the numbers | `4_SSAS/FuzzyFactory_SSAS` (Browser tab of `FuzzyFactory.cube`) |
| Excel PivotTable and PivotChart | Drag-and-drop analysis of the cube by an analyst; 1 sheet per question, each with a PivotChart | `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` |
| MDX in SSMS | Exact query for each question, using MDX functions (PARALLELPERIOD, DESCENDANTS, TOPCOUNT, FILTER…) | `4_SSAS/mdx/Q01.mdx` … `Q10.mdx` |
| Power BI Desktop | Interactive report for managers: 4 pages, slicers for year, device and channel group | `4_SSAS/PowerBI/FuzzyFactory.pbix` |

**Manual analysis on SSAS.** SSMS 22 no longer ships the Cube Browser, so the cube is browsed in the **Browser tab** of the cube designer in Visual Studio (SSAS project `FuzzyFactory_SSAS`, file `FuzzyFactory.cube`). For every question, the analyst drags the needed attributes or hierarchies from the metadata pane to the grid, then the base measures (folder *Fact Session*) and the calculated members (listed directly under *Measures*). Filters go in the filter pane above the grid; when a hierarchy member is chosen there, only the leaf member must be ticked, because ticking its parents too adds all their children to the filter. The Browser shows ratios without number formatting, so 0.0683 is read as 6.83%. The Excel PivotTable connected to the same cube repeats each analysis in a sheet that can be saved, formatted and charted.

**Validation.** Before any comment is written, every result was compared with the reference answers computed independently with pandas from the dataset (`4_SSAS/mdx/expected/`). The Cube Browser, MDX, Excel and Power BI all match these answers for **10/10 questions**.

### 4.1.1. Excel connection

Excel connects to the cube once with **Data → Get Data → From Database → From Analysis Services** (server `localhost`, Windows Authentication, database `FuzzyFactory_SSAS`, cube `FuzzyFactory`). Each question is a PivotTable on its own sheet `Q01`…`Q10`, and all sheets share the same connection. In the PivotTable field list, base measures are in the *Fact Session* group, calculated ratios in the *Values* group, and each dimension shows its hierarchies (Calendar, Channel Hierarchy, Product Mix…). Two practical points: an OLAP PivotTable ignores the number format set in *Value Field Settings*, so percentage and currency formats are applied to the cells with *Preserve cell formatting on update* turned on; and Order Mix attributes that are not in a hierarchy (Primary Product, Cross Sell Product) are found under *More Fields*. Each sheet also has a PivotChart built from its PivotTable (Insert → PivotChart, field buttons hidden), so the trend or comparison can be read at a glance: a combo chart with the ratio on a secondary axis for Q1, Q2 and Q6, lines for Q3, Q4 and Q7, columns for the funnel of Q5, and 100% stacked bars or columns for the channel and product mixes of Q8, Q9 and Q10.

### 4.1.2. Power BI report

Power BI Desktop connects to the cube with **Get data → Analysis Services → Connect live** (server `localhost`, database `FuzzyFactory_SSAS`) [4]. With a live connection, Power BI stores no copy of the data: every visual sends a query to the cube, so the calculated members of Chapter 3 (Conversion Rate, AOV, Gross Margin %…) are reused as they are and the totals always match the cube. The report has 4 pages, one per management theme. Each page has the same 3 slicers (Year, Device Type, Channel Group) so a manager can look at any question for one year, one device or one channel group.

Table: Pages of the Power BI report
| Page | Theme | Questions |
|---|---|---|
| Growth overview | Overall growth, 4 KPI cards | Q1 |
| Marketing performance | Channels, campaigns, devices, visitor types | Q2, Q3, Q8, Q9 |
| On-site behaviour | Landing pages and purchase funnel | Q4, Q5 |
| Products and quality | Product revenue and margin, refunds, cross-selling | Q6, Q7, Q10 |

![Power BI page 1: Growth overview (KPI cards and question 1).](../images/C4_00_powerbi_page1.png)

![Power BI page 2: Marketing performance (questions 2, 3, 8 and 9).](../images/C4_00_powerbi_page2.png)

![Power BI page 3: On-site behaviour (questions 4 and 5).](../images/C4_00_powerbi_page3.png)

![Power BI page 4: Products and quality (questions 6, 7 and 10).](../images/C4_00_powerbi_page4.png)

The following sections go through the questions one by one. For each question: the SSAS Cube Browser, the Power BI visual, the MDX query, the Excel PivotTable and PivotChart, then the findings and the recommended decision.

## 4.2. Question 1. How do traffic, orders, conversion rate and revenue grow over time?

### 4.2.1. SSAS Cube Browser

Rows: **Year** and **Quarter** of the Date dimension. Measures: Session Count, Is Order, Revenue and Conversion Rate. The 2014-Q1 row shows 46,779 sessions, 3,069 orders and 190,771.14 USD of revenue, and 2015-Q1 a conversion rate of 0.0844 (8.44%).

![Question 1 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q01_a_browser.png)

### 4.2.2. Power BI report

On the *Growth overview* page, a **line and clustered column chart** puts Revenue (columns) and Conversion Rate (line, secondary axis) on the Calendar hierarchy, shown at Year → Quarter level and sorted by time. Above it, 4 cards give the totals for the current slicer selection: 473K sessions, 6.83% conversion, 1.94M USD revenue and 32K orders.

![Power BI visual for question 1: revenue and conversion rate by quarter.](../images/C4_Q01_b_powerbi.png)

### 4.2.3. MDX query

::mdx ../../4_SSAS/mdx/Q01.mdx

*Technique:* the **Calendar** hierarchy goes from year down to quarter. The calculated member `Revenue YoY` uses `PARALLELPERIOD([Date].[Calendar].[Year], 1, CurrentMember)` to get **the same quarter of the previous year**, then computes the growth rate. The 2012 quarters have no previous year, so they return NULL.

![MDX result of question 1 in SSMS.](../images/C4_Q01_c_mdx.png){w=9}

*Result:* conversion rises overall from 3.19% (2012-Q1) to 8.44% (2015-Q1). Each quarter of 2014 has 163% to 187% more revenue than the same quarter of 2013, and 2015-Q1 is still up 78.4% on 2014-Q1.

### 4.2.4. Excel PivotTable and PivotChart

Rows: **Date › Calendar** at Year level, with 2014 and 2015 expanded to Quarter (the + button drills down any year). Values: Session Count, Is Order, Revenue, Conversion Rate. The 2014 row shows 1,075,612.19 USD of revenue and the 2015 row a conversion rate of 8.44%, the same as the reference answer.

![Excel PivotTable and PivotChart for question 1 (sheet Q01).](../images/C4_Q01_d_excel.png)

### 4.2.5. Findings and decision

The business grows very fast: revenue reached 393,248 USD in 2013 and 1,075,612 USD in 2014 (2.74 times). Growth comes from both traffic (2014 sessions are 2.07 times 2013) and quality, as the conversion rate rose every year from 4.14% (2012) to 6.60% (2013), 7.22% (2014) and 8.44% (Q1 2015). Every year, revenue peaks in November–December (November 2012, December 2013, December 2014). 2015 only has data up to 19/03, so it cannot be compared as a full year; quarter on quarter, Q1 2015 is still 78.4% above Q1 2014.

**Decision:** build stock and raise the ad budget from mid-November. The size of the uplift can be read from the November–December months of previous years.

## 4.3. Question 2. Which channel performs best when drilling Channel Group → Source → Campaign?

### 4.3.1. SSAS Cube Browser

Rows: **Channel Group → Source → Campaign**. Measures: Session Count, Conversion Rate and Bounce Rate. gsearch nonbrand has 282,706 sessions at 6.66% conversion, while the socialbook pilot campaign converts only 1.08% with an 87.07% bounce rate.

![Question 2 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q02_a_browser.png)

### 4.3.2. Power BI report

On the *Marketing performance* page, a **matrix** shows the Channel Hierarchy expanded down to Campaign, with Session Count, Conversion Rate, Revenue per Session and Bounce Rate. Conditional background colours on Conversion Rate make the weak campaign (socialbook pilot, 1.08%) stand out immediately.

![Power BI matrix for question 2: performance by channel group, source and campaign.](../images/C4_Q02_b_powerbi.png){w=9}

### 4.3.3. MDX query

::mdx ../../4_SSAS/mdx/Q02.mdx

*Technique:* `DESCENDANTS(..., [Campaign])` returns all 9 campaigns at the leaf level. `ORDER(..., BDESC)` sorts by Conversion Rate in descending order and ignores the parent–child order (B = break hierarchy). The two calculated members `Source` and `Channel Group` get the parent names with `CurrentMember.Parent.Name`, to tell apart campaigns with the same name (brand, organic).

![MDX result of question 2 in SSMS.](../images/C4_Q02_c_mdx.png)

*Result:* among paid campaigns, bsearch brand is the best (8.86%, 5.45 USD per session). gsearch nonbrand brings 282,706 sessions (59.8% of traffic) and 1,124,414.21 USD but converts at only 6.66%. socialbook pilot is almost useless: 1.08% conversion, 87.07% bounce, 0.73 USD per session.

### 4.3.4. Excel PivotTable and PivotChart

Rows: **Channel › Channel Hierarchy** expanded to Campaign. Values: Session Count, Conversion Rate, Revenue per Session, Bounce Rate. The analyst can collapse a channel group to compare at group level, or expand it to compare campaigns.

![Excel PivotTable and PivotChart for question 2 (sheet Q02).](../images/C4_Q02_d_excel.png)

### 4.3.5. Findings and decision

Paid Search brings 80.1% of traffic (378,858 sessions) and 79.7% of revenue, but its conversion rate (6.82%) is lower than the two free channels, Organic Search (7.51%) and Direct Type-in (7.15%). At campaign level, bsearch brand is the best campaign **among paid campaigns** (8.86%, 5.45 USD per session). gsearch nonbrand is the largest campaign (282,706 sessions, 59.8% of traffic) with 6.66% conversion. Paid Social is the weakest: socialbook pilot converts only 1.08%, with 87.07% bounce, and each session brings 0.73 USD, less than a fifth of the average (4.10 USD).

**Decision:** stop socialbook pilot, keep desktop_targeted as a test (5.15%), and give brand campaigns priority in the budget.

## 4.4. Question 3. For the largest channel (gsearch nonbrand), how does the conversion gap between desktop and mobile change by quarter?

### 4.4.1. SSAS Cube Browser

Filter pane: Campaign = **nonbrand** under gsearch (only the leaf member is ticked; ticking the parent levels as well would include all of Paid Search). Rows: **Year**, **Quarter** and **Device Type**. Measures: Session Count, Is Order and Conversion Rate. In 2015-Q1, desktop has 24,652 sessions, 2,633 orders and a 10.68% conversion rate.

![Question 3 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q03_a_browser.png)

### 4.4.2. Power BI report

A **clustered column chart** shows Conversion Rate by Year → Quarter, with Device Type as the legend. A visual-level filter keeps only the gsearch nonbrand campaign. Data labels show the two rates of each quarter, for example 10.68% (desktop) against 3.74% (mobile) in 2015-Q1.

![Power BI visual for question 3: gsearch nonbrand conversion rate by quarter and device.](../images/C4_Q03_b_powerbi.png)

### 4.4.3. MDX query

::mdx ../../4_SSAS/mdx/Q03.mdx

*Technique:* the `WHERE` clause uses the gsearch nonbrand campaign as a **slicer**, so every cell is computed on this campaign only. `CROSSJOIN` of measures with devices on the column axis puts desktop and mobile side by side.

![MDX result of question 3 in SSMS.](../images/C4_Q03_c_mdx.png)

*Result:* desktop rises from 4.43% (2012-Q1) to 10.68% (2015-Q1), while mobile only goes from 1.38% to 3.74%. The gap widens from 3.1 to 6.9 percentage points, so bids should be set separately by device.

### 4.4.4. Excel PivotTable and PivotChart

Filter: **Channel Hierarchy** = Paid Search › gsearch › nonbrand (with *Select Multiple Items*). Rows: **Date › Calendar** at Quarter level. Columns: **Device Type**. Values: Conversion Rate.

![Excel PivotTable and PivotChart for question 3 (sheet Q03).](../images/C4_Q03_d_excel.png)

### 4.4.5. Findings and decision

On the largest campaign, desktop converts 2.2 to 4.4 times better than mobile in every quarter. Over 3 years, desktop conversion rose from 4.43% (Q1 2012) to 10.68% (Q1 2015), while mobile only went from 1.38% to 3.74%. The absolute gap therefore widened from 3.1 to 6.9 percentage points. Since Q2 2014 mobile has almost stopped improving (3.5–3.9%), while desktop keeps rising.

**Decision:** bid by device: raise desktop bids and lower mobile bids until the mobile experience improves (see Question 5).

## 4.5. Question 4. Within the same channel, device and period, which landing page wins each A/B test?

### 4.5.1. SSAS Cube Browser

Filter pane: Campaign = gsearch **nonbrand** and Device Type = **desktop**. Rows: **Quarter** and **Landing Url**. Measure: Conversion Rate. In 2014-Q3, /lander-5 converts 10.34% against 8.27% for /lander-2.

![Question 4 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q04_a_browser.png)

### 4.5.2. Power BI report

On the *On-site behaviour* page, a **matrix** has the quarters in rows and the landing pages in columns, with Conversion Rate as the value. Visual-level filters keep gsearch nonbrand, Paid Search and desktop only, so every cell compares pages under the same conditions. Empty cells are pages that were not live in that quarter.

![Power BI matrix for question 4: conversion rate by quarter and landing page (gsearch nonbrand, desktop).](../images/C4_Q04_b_powerbi.png){w=9}

### 4.5.3. MDX query

::mdx ../../4_SSAS/mdx/Q04.mdx

*Technique:* `NON EMPTY CROSSJOIN` of 3 sets (quarter × device × landing page) keeps only the combinations that have sessions, that is, the pages actually live in each quarter. The slicer fixes the channel so the comparison is fair.

![MDX result of question 4 in SSMS (first part).](../images/C4_Q04_c_mdx.png)

![MDX result of question 4 in SSMS (continued).](../images/C4_Q04_c2_mdx.png)

*Result:* on desktop, the new page won 3 of the 4 tests. In 2012-Q3, /lander-1 converts at 4.73% against 4.28% for /home. In 2013-Q1, /lander-2 reaches 7.65% against 6.69% for /lander-1. In 2014-Q3, /lander-5 reaches 10.34% (bounce 34.81%) against 8.27% for /lander-2 (bounce 42.42%). The exception is /lander-4, which lost to /lander-2 in 2014-Q1 (7.82% against 9.18%) and 2014-Q2 (7.49% against 8.87%). /lander-3 ran only for mobile, so its low conversion (3.3–3.9% per quarter) comes from the device, not the page.

### 4.5.4. Excel PivotTable and PivotChart

Filters: **Channel Hierarchy** = gsearch nonbrand, **Device Type** = desktop. Rows: **Date › Calendar** at Quarter level. Columns: **Landing Page › Landing Url**. Values: Conversion Rate.

![Excel PivotTable and PivotChart for question 4 (sheet Q04).](../images/C4_Q04_d_excel.png)

### 4.5.5. Findings and decision

An overall comparison is misleading: /lander-3 serves mobile only, so its 3.39% conversion is the lowest of all pages, but the cause is the device, not the page. A fair comparison within the gsearch nonbrand campaign, on desktop and in the same quarter, shows /lander-1 beating /home in Q3 2012 (4.73% vs 4.28%, bounce 47.9% vs 55.9%), /lander-2 beating /lander-1 in Q1 2013 (7.65% vs 6.69%) and /lander-5 beating /lander-2 in Q3 2014 (10.34% vs 8.27%, bounce 34.8% vs 42.4%). /lander-4 lost its test against /lander-2 in Q1–Q2 2014 (7.82% vs 9.18%) and was stopped. After each test the business kept the winning page, and the data confirms that these were the right calls.

**Decision:** keep /lander-5 as the desktop landing page. Every future A/B test must compare pages within the same channel, device and period.

## 4.6. Question 5. Where does the purchase funnel lose the most visitors, and how do desktop and mobile differ?

### 4.6.1. SSAS Cube Browser

No filter. Rows: **Device Type**. Measures: Session Count and the funnel measures Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing and Is Order. Desktop goes from 327,027 sessions to 27,805 orders, mobile from 145,844 sessions to 4,508 orders.

![Question 5 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q05_a_browser.png)

### 4.6.2. Power BI report

Two **funnel charts**, one filtered to desktop and one to mobile, show the number of sessions reaching each step: Session Count → Reached Products → Reached Product Page → Reached Cart → Reached Shipping → Reached Billing → Is Order. Desktop ends at 8.5% of sessions placing an order, mobile at only 3.1%.

![Power BI funnels for question 5: purchase funnel on desktop and on mobile.](../images/C4_Q05_b_powerbi.png){w=9}

### 4.6.3. MDX query

::mdx ../../4_SSAS/mdx/Q05.mdx

*Technique:* the step rates are calculated members already defined in the cube's MDX Script (Chapter 3), so the query only lists measures. Each rate is the number of sessions reaching the next step divided by the number reaching the previous step.

![MDX result of question 5 in SSMS.](../images/C4_Q05_c_mdx.png)

*Result:* on both devices the biggest drop is from the product page to the cart (desktop 46.05%, mobile 42.12%). Mobile is worse than desktop at every step, most of all at the step into the product page (68.21% against 84.86%).

### 4.6.4. Excel PivotTable and PivotChart

Rows: **Device Type**. Values: the 6 funnel counts (Reached Products … Is Order) and the 6 step rates *Step: … Rate*, which are calculated members of the cube. The mobile cart rate (42.12%) is read directly from the sheet.

![Excel PivotTable and PivotChart for question 5 (sheet Q05).](../images/C4_Q05_d_excel.png)

### 4.6.5. Findings and decision

The biggest drop on both devices is from the product page to the cart: only 46.0% (desktop) and 42.1% (mobile) of product page viewers add to cart. Mobile is worse than desktop at every step, with the largest gaps at Products → product page (68.2% vs 84.9%), shipping → billing (70.7% vs 83.0%) and landing page → Products (47.3% vs 58.8%). Overall, 100 desktop sessions produce 8.5 orders, while 100 mobile sessions produce only 3.1.

**Decision:** prioritise redesigning the product listing page and the checkout steps on mobile. The product page on both devices needs tests to raise the add-to-cart rate.

## 4.7. Question 6. Which primary product drives revenue, gross profit and gross margin?

### 4.7.1. SSAS Cube Browser

No filter. Rows: **Primary Product** (Order Mix dimension). Measures: Is Order, Revenue, Gross Profit and Gross Margin %. The Original Mr. Fuzzy has 23,861 orders, 1,419,767.82 USD of revenue and a gross margin of 0.6198 (61.98%).

![Question 6 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q06_a_browser.png)

### 4.7.2. Power BI report

On the *Products and quality* page, a **line and clustered column chart** shows Revenue and Gross Profit (columns) and Gross Margin % (line) by Primary Product, with the No Order member filtered out. The line shows at a glance that the largest product has the lowest margin.

![Power BI visual for question 6: revenue, gross profit and gross margin by primary product.](../images/C4_Q06_b_powerbi.png){w=12}

### 4.7.3. MDX query

::mdx ../../4_SSAS/mdx/Q06.mdx

*Technique:* `TOPCOUNT(..., 4, [Revenue])` returns the 4 products with the highest revenue (leaving out the No Order row). The calculated member `Revenue Share` divides the product's revenue by the revenue of `[Primary Product].[All]`.

![MDX result of question 6 in SSMS.](../images/C4_Q06_c_mdx.png)

*Result:* Mr. Fuzzy brings 73.24% of revenue (1,419,767.82 USD) but has the lowest gross margin (61.98%). Sugar Panda and Mini Bear reach about 67.7–67.9%.

### 4.7.4. Excel PivotTable and PivotChart

Rows: **Order Mix › Primary Product** (No Order removed). Values: Is Order, Revenue, Gross Profit, Gross Margin %.

![Excel PivotTable and PivotChart for question 6 (sheet Q06).](../images/C4_Q06_d_excel.png)

### 4.7.5. Findings and decision

Mr. Fuzzy accounts for 73.2% of revenue (1,419,768 USD) and 74% of orders, but has the lowest gross margin (62.0%). Sugar Panda (67.7%) and Mini Bear (67.9%) earn about 6 percentage points more margin but still hold a small share (9.3% and 1.0% of revenue). Mr. Fuzzy's margin rose slightly from 61.0% (2012) to 62.4% (2014), thanks to cross-sell items with a higher margin.

**Decision:** keep relying on Mr. Fuzzy for revenue, but give Sugar Panda more display space and advertising to lift the overall margin.

## 4.8. Question 7. How does each product's refund rate move by quarter? Which quarters are abnormal?

### 4.8.1. SSAS Cube Browser

No filter. Rows: **Year**, **Quarter** and **Primary Product**. Measure: Primary Refund Rate. The Original Mr. Fuzzy reaches 0.0833 (8.33%) in 2012-Q3 and 0.1061 (10.61%) in 2014-Q3; The Birthday Sugar Panda starts at 9.00% in 2013-Q4. The grid is longer than the screen, so only the first quarters are shown.

![Question 7 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q07_a_browser.png)

### 4.8.2. Power BI report

A **line chart** shows Primary Refund Rate by Year → Quarter, one line per primary product. A red dashed constant line at 8% (Analytics pane) marks the alert threshold, so the abnormal quarters are the points above it: Mr. Fuzzy in 2012-Q3 and 2014-Q3, and Sugar Panda in its first two quarters.

![Power BI visual for question 7: primary refund rate by quarter and product, with the 8% threshold.](../images/C4_Q07_b_powerbi.png){w=12}

### 4.8.3. MDX query

::mdx ../../4_SSAS/mdx/Q07.mdx

*Technique:* `FILTER` on the `CROSSJOIN` of product × quarter keeps the pairs whose Primary Refund Rate is above 8%. Empty cells (products not yet launched) drop out by themselves because NULL is not greater than 0.08.

![MDX result of question 7 in SSMS.](../images/C4_Q07_c_mdx.png)

*Result:* there are 4 abnormal quarters: Mr. Fuzzy in 2012-Q3 (8.33%) and above all **2014-Q3 (10.61%, 310 refunded items)**; Sugar Panda in 2013-Q4 (9.00%, its launch quarter) and 2014-Q1 (8.42%).

### 4.8.4. Excel PivotTable and PivotChart

Rows: **Date › Calendar** at Quarter level. Columns: **Primary Product** (No Order removed). Values: Primary Refund Rate. Empty cells are quarters before a product was launched.

![Excel PivotTable and PivotChart for question 7 (sheet Q07).](../images/C4_Q07_d_excel.png)

### 4.8.5. Findings and decision

Mr. Fuzzy's refund rate usually sits between 2.9% and 6.9% per quarter (excluding 2012-Q1, which had only 60 orders), but two quarters break the 8% threshold: Q3 2012 (8.33%) and above all Q3 2014 (10.61%, 310 items refunded). The next quarter it fell back to 3.30%, which suggests a one-off incident with a specific cause (for example a faulty batch) that was then fixed. Sugar Panda also exceeded 8% in its first two quarters after launch (9.00% and 8.42%).

**Decision:** set a quarterly 8% refund alert per product. For new products, run stricter quality checks during their first 2 quarters.

## 4.9. Question 8. Which channels do returning visitors come from, and how much better do they convert than new visitors?

### 4.9.1. SSAS Cube Browser

No filter. Rows: **Visitor Type** and **Channel Group**. Measures: Session Count and Conversion Rate. Summed over channels, new visitors have 394,318 sessions and repeat visitors 78,553; repeat visitors come only from Paid Search, Organic Search and Direct Type-in (there is no Repeat × Paid Social row), and convert better than new visitors on each of these channels.

![Question 8 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q08_a_browser.png)

### 4.9.2. Power BI report

A **100% stacked bar chart** shows Session Count by Visitor Type, split by Channel Group. Each bar adds up to 100%, so it reads directly as the channel mix of new and of returning visitors (Paid Search 89.43% of new visitors; Organic 34.51% and Direct 32.10% of returning visitors).

![Power BI visual for question 8: channel mix of new and returning visitors.](../images/C4_Q08_b_powerbi.png)

### 4.9.3. MDX query

::mdx ../../4_SSAS/mdx/Q08.mdx

*Technique:* `CROSSJOIN` of visitor type with channel group. The `Session Share` measure divides by the total of `[Channel].[All]` while keeping the current visitor type, so it gives the channel share **within each visitor type**. `NON EMPTY` removes the Repeat × Paid Social combination, which has no sessions.

![MDX result of question 8 in SSMS.](../images/C4_Q08_c_mdx.png)

*Result:* new visitors come mostly from ads (Paid Search 89.43%). 66.6% of returning visitors come through free channels (Organic 34.51%, Direct 32.10%). Returning visitors convert better in every channel, for example 8.16% against 6.72% in Paid Search.

### 4.9.4. Excel PivotTable and PivotChart

Rows: **Visitor Type**. Columns: **Channel › Channel Group**. Values: Session Count shown as **% of Row Total**. A second small PivotTable shows Conversion Rate by Visitor Type (6.64% new, 7.83% returning).

![Excel PivotTable and PivotChart for question 8 (sheet Q08).](../images/C4_Q08_d_excel.png)

### 4.9.5. Findings and decision

Returning visitors make up 16.6% of sessions but convert better (7.83% vs 6.64%) and bring 4.74 USD per session against 3.97 USD for new visitors. More importantly, 66.6% of returning visitors' sessions come from free channels (Organic 34.5%, Direct 32.1%), against only 7.9% for new visitors. Customers who already know the brand tend to find the website again without ads.

**Decision:** there is no need to pay for ads to bring back existing customers. Past buyers can be excluded from paid ad audiences to save budget.

## 4.10. Question 9. Is the business becoming less dependent on paid ads?

### 4.10.1. SSAS Cube Browser

No filter. Rows: **Year**, **Quarter** and **Channel Group**. Measure: Session Count. In 2012-Q1, Paid Search has 1,862 of the 1,879 sessions (99.1%); the share of the free channels grows over the following years. The grid is longer than the screen, so only the first quarters are shown.

![Question 9 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q09_a_browser.png)

### 4.10.2. Power BI report

A **100% stacked area chart** shows Session Count by Year → Quarter, split by Channel Group. The Paid Search area shrinks over time while the Organic Search and Direct Type-in areas grow.

![Power BI visual for question 9: channel mix by quarter.](../images/C4_Q09_b_powerbi.png)

### 4.10.3. MDX query

::mdx ../../4_SSAS/mdx/Q09.mdx

*Technique:* the calculated member `[Free (Organic + Direct)]` is defined **on the Channel dimension** and adds up the two free channel groups. Because the groups share the same denominator, adding their shares gives the share of their total. The measure goes in the `WHERE` clause.

![MDX result of question 9 in SSMS.](../images/C4_Q09_c_mdx.png)

*Result:* Paid Search falls from 99.10% (2012-Q1) to 76.77% (2015-Q1). Free channels grow from 0.90% to 23.23%.

### 4.10.4. Excel PivotTable and PivotChart

Rows: **Date › Calendar** at Quarter level. Columns: **Channel Group**. Values: Session Count shown as **% of Row Total**, so each quarter adds up to 100%.

![Excel PivotTable and PivotChart for question 9 (sheet Q09).](../images/C4_Q09_d_excel.png)

### 4.10.5. Findings and decision

The share of sessions from Paid Search fell from 99.1% (Q1 2012) to 76.8% (Q1 2015). Over the same period the two free channels grew from 0.9% to 23.2%. The trend is downward overall, with small reversals; the biggest dip in Paid Search is Q1 2014 (70.9%), when the socialbook test took 10.9% of sessions. Growing free traffic is a sign of a stronger brand.

**Decision:** track the share of free channels as a brand health indicator. As it grows, the budget for brand campaigns can be reduced gradually without losing much traffic.

## 4.11. Question 10. How does cross-selling change the order value, and which primary product pulls which cross-sell product?

### 4.11.1. SSAS Cube Browser

No filter. Rows: **Primary Product** and **Cross Sell Product** (Order Mix dimension). Measure: Is Order. The Original Mr. Fuzzy is sold alone in 18,104 orders and with The Hudson River Mini bear in 3,126 orders, the most common pair.

![Question 10 in the SSAS Cube Browser (Browser tab of the cube in Visual Studio).](../images/C4_Q10_a_browser.png)

### 4.11.2. Power BI report

Two visuals answer this question. A **matrix** crosses Primary Product (rows) with Cross Sell Product (columns), with Is Order as the value. Below it, a **line and clustered column chart** shows AOV (columns) and Cross-sell Rate (line) by quarter: the order value jumps when cross-selling starts at the end of 2013.

![Power BI visuals for question 10: primary × cross-sell product matrix, and AOV and cross-sell rate by quarter.](../images/C4_Q10_b_powerbi.png)

### 4.11.3. MDX query

::mdx ../../4_SSAS/mdx/Q10.mdx

*Technique:* two attributes of the same Order Mix dimension on two axes form a matrix. SSAS keeps only the combinations that really exist (auto-exists). `EXCEPT` removes the No Order row. `NON EMPTY` removes empty columns.

![MDX result of question 10 in SSMS.](../images/C4_Q10_c_mdx.png)

*Result:* 24,601 of the 32,313 orders (76.1%) have no cross-sell item. The most common pair is Mr. Fuzzy + Mini Bear (3,126 orders). Mini Bear is the primary product of only 581 orders but is cross-sold 4,437 times, so it is a product made for cross-selling.

### 4.11.4. Excel PivotTable and PivotChart

First PivotTable: Rows **Primary Product**, Columns **Cross Sell Product** (both under *More Fields* of Order Mix), Values Is Order. Second PivotTable: Rows **Calendar** at Quarter level, Values Cross-sell Rate and AOV.

![Excel PivotTable and PivotChart for question 10 (sheet Q10).](../images/C4_Q10_d_excel.png)

### 4.11.5. Findings and decision

Cross-selling started at the end of September 2013. The cross-sell rate quickly reached about 35% of orders from Q2 2014 and stayed at 33.7–36.0%. As a result, the average order value (AOV) rose from 51.73 USD in Q3 2013, just before cross-selling, to a peak of 64.49 USD in Q3 2014. The most common pair is Mr. Fuzzy + Mini Bear (3,126 orders). Mini Bear sells mostly as a cross-sell: 4,437 cross-sell items against 581 sold as the primary product.

**Decision:** use Mini Bear as the default cross-sell suggestion for every primary product, instead of advertising it as a standalone product.

## 4.12. Summary of the answers

Table 4.3 brings the ten answers together. Each row gives the short answer, the figures that support it (identical in the Cube Browser, MDX, Excel and Power BI) and the decision it leads to.

Table: Summary of the answers to the ten questions {small}
| # | Question | Answer | Key figures | Decision |
|---|---|---|---|---|
| 1 | Growth over time | Revenue and conversion grow every year, with a November–December peak | Revenue 393,248 USD (2013) → 1,075,612 USD (2014); conversion 4.14% → 8.44% (2012 → Q1 2015) | Build stock and raise the ad budget from mid-November |
| 2 | Channel performance | Paid Search brings most traffic; free channels convert better; socialbook pilot is the weakest campaign | Paid Search 80.1% of sessions, 6.82%; Organic 7.51%; bsearch brand 8.86%; socialbook pilot 1.08% | Stop socialbook pilot; prioritise brand campaigns |
| 3 | gsearch nonbrand by device | Desktop converts 2.2–4.4 times better than mobile and the gap widens | Desktop 4.43% → 10.68%; mobile 1.38% → 3.74% | Bid separately by device |
| 4 | Landing page A/B tests | Each test was won by the newer page except /lander-4 | /lander-5 10.34% vs /lander-2 8.27% (Q3 2014, desktop) | Keep /lander-5; test within the same channel, device and period |
| 5 | Purchase funnel | Product page → cart is the biggest drop; mobile is worse at every step | Add to cart 46.0% desktop, 42.1% mobile; 8.5 vs 3.1 orders per 100 sessions | Redesign mobile product listing and checkout |
| 6 | Primary products | Mr. Fuzzy drives revenue but has the lowest margin | Mr. Fuzzy 73.2% of revenue, margin 62.0%; Sugar Panda 67.7%; Mini Bear 67.9% | Promote Sugar Panda to lift the margin |
| 7 | Refund rate | Two abnormal Mr. Fuzzy quarters and a high start for Sugar Panda | Mr. Fuzzy Q3 2014 10.61%; Sugar Panda 9.00% and 8.42% | 8% quarterly refund alert; stricter checks for new products |
| 8 | Returning visitors | Returning visitors convert better and come mostly from free channels | 7.83% vs 6.64%; 66.6% of returning sessions from free channels | Exclude past buyers from paid ad audiences |
| 9 | Dependence on paid ads | Dependence on Paid Search is falling | Paid Search share 99.1% (Q1 2012) → 76.8% (Q1 2015) | Track the free-channel share as a brand health KPI |
| 10 | Cross-selling | Cross-selling lifted the order value; Mini Bear is the natural add-on | AOV 51.73 → 64.49 USD; Mr. Fuzzy + Mini Bear 3,126 orders | Make Mini Bear the default cross-sell suggestion |

# CHAPTER 5. DATA MINING: SESSION CLUSTERING


## 5.1. Problem

Chapter 4 answers questions along one dimension at a time (channel, device, landing page…). Management also needs a combined view: **which behaviour groups the website visitors fall into, how large each group is and how much revenue it brings**, so that each group can get its own marketing action.

This is a **clustering** problem (unsupervised learning): the data has no group labels, and the algorithm groups sessions with similar behaviour by itself. The team chose 2 algorithms from 2 different families, both implemented with scikit-learn [5]:

Table: The two clustering algorithms
| | K-Means | Agglomerative (Ward) |
|---|---|---|
| Family | Partitioning | Hierarchical, bottom-up |
| Idea | Pick k centres, assign each point to the nearest centre, move the centres, repeat until stable | Each point starts as a cluster; each step merges the 2 clusters that increase the total within-cluster variance the least |
| k chosen in advance | Yes | No, the dendrogram is cut at the desired level |
| Complexity | Close to linear in the number of points | Quadratic in the number of points (needs a distance matrix) |

**Why not classification:** the team tried to predict whether a session buys, without using funnel flags (to avoid label leakage). The AUC was only about 0.58–0.61, and the 93.3% accuracy equals simply predicting "no purchase" for every session, since 93.2% of sessions do not buy. Such a model does not help any decision.

## 5.2. Data and features

The notebook reads `Fact_Session` joined to the dimension tables from the `FuzzyFactoryDW` warehouse (472,871 sessions). Data mining therefore reuses the warehouse built in Chapter 2 instead of a separate data source. Each session is described by 6 features:

Table: Clustering features
| Feature | How it is computed | Meaning |
|---|---|---|
| LogPages | log(1 + pages viewed) | Engagement |
| FunnelDepth | number of funnel steps reached (0–6) | Purchase intent |
| IsMobile | 1 if on mobile | Device |
| IsRepeat | 1 if a returning visitor | Brand familiarity |
| IsPaid | 1 if from a paid channel | Traffic source |
| IsLander | 1 if the landing page is a lander | Landing page type |

Both algorithms use Euclidean distance, so all features are scaled with `StandardScaler` (mean 0, standard deviation 1). Without scaling, FunnelDepth (0–6) would dominate the 0/1 features.

## 5.3. Choosing the number of clusters

![Choosing k](../images/C5_01_choose_k.png)

*Figure 5.1. Inertia and silhouette of K-Means for k = 2…8.*

Table: Inertia and silhouette of K-Means by number of clusters
| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Inertia (thousands) | 1,837 | 1,344 | 1,043 | 922 | 767 | 649 | 542 |
| Silhouette | 0.458 | 0.422 | 0.466 | 0.471 | 0.540 | 0.563 | 0.610 |

The team chose **k = 4**:
- Inertia drops by about 300 thousand from k = 3 to 4, but only by about 120 thousand from 4 to 5.
- Silhouette is higher at k = 4 than at k = 3. It keeps rising at k = 6–8 because 4 features are 0/1, so a larger k only splits groups by individual 0/1 combinations. Those clusters are well separated but add no business meaning.
- 4 clusters are enough to separate device and funnel depth while staying easy to explain to decision makers.

## 5.4. K-Means results

K-Means (k = 4, 10 initialisations) runs on all 472,871 sessions. Cluster names are assigned by rules read from the cluster profile (the cluster with the highest FunnelDepth, the cluster with the lowest lander share, then the remaining 2 split by device), so a re-run gives the same names.

Table: Profile of the 4 K-Means clusters (mean values; flags are shares of sessions)
| Measure | Paid ad → lander, desktop | Home page / returning | Paid ad → lander, mobile | Deep funnel |
|---|---|---|---|---|
| Sessions | 201,645 | 103,387 | 96,641 | 71,198 |
| Share of sessions | 42.6% | 21.9% | 20.4% | 15.1% |
| Pages per session | 1.77 | 2.42 | 1.74 | 5.79 |
| Funnel depth (0–6) | 0.77 | 1.42 | 0.74 | 4.79 |
| Mobile | 0% | 38.9% | 100% | 12.6% |
| Returning visitor | 0% | 73.0% | 0% | 4.3% |
| Paid channel | 100% | 22.4% | 100% | 95.7% |
| Lander page | 92.6% | 0% | 90.8% | 85.3% |
| Conversion rate | 0.0% | 3.9% | 0.0% | 39.8% |
| Revenue per session (USD) | 0.00 | 2.35 | 0.00 | 23.82 |

![Cluster profile](../images/C5_03_cluster_profile.png)

*Figure 5.2. Profile of the 4 K-Means clusters. Darker means a higher mean value.*

![Cluster value](../images/C5_04_cluster_value.png)

*Figure 5.3. Average revenue per session and conversion rate of each cluster.*

**Findings:**
- 63% of sessions (the 2 "Paid ad → lander" clusters) are new visitors from ads who view about 1.7 pages and leave with **no orders at all**. This is most of the ad spend that brings no revenue.
- The **Deep funnel** cluster is only 15.1% of sessions but brings **87.5% of revenue** (1.70 million USD) at a 39.8% conversion rate.
- The **Home page / returning** cluster is mostly returning visitors (73%) from free channels (only 22.4% paid). It brings 12.5% of revenue at almost no ad cost.

## 5.5. Agglomerative results

Agglomerative clustering needs the distance between every pair of sessions. For 472,871 sessions that matrix needs about 900 GB of memory, so the algorithm runs on a **random sample of 8,000 sessions**. K-Means is evaluated on the same sample for a fair comparison.

The dendrogram is drawn with the `linkage` and `dendrogram` functions of SciPy [6].

![Dendrogram](../images/C5_02_dendrogram.png)

*Figure 5.4. Agglomerative (Ward) dendrogram on a sample of 8,000 sessions. The red line cuts the tree into 4 clusters.*

The Ward distances of the last 6 merges are 69 → 74 → 84 → 99 → 145 → 161. The largest jump is from 99 to 145 (merging 3 clusters into 2), so the dendrogram alone would suggest 3 clusters. The team keeps 4 because the 4th cluster separates mobile from desktop, which is key to the device bidding decision (Question 3, Chapter 4).

The Agglomerative profile (on the sample) shows the same 4 groups as K-Means: desktop lander 42.9%, home page/returning 24.3%, mobile lander 18.6%, deep funnel 14.2% (conversion 49.4%).

## 5.6. Comparing the two algorithms

Table: Comparison of K-Means and Agglomerative (Ward)
| Measure (same sample of 8,000 sessions) | K-Means | Agglomerative (Ward) |
|---|---|---|
| Silhouette (higher is better) | **0.469** | 0.455 |
| Davies-Bouldin (lower is better) | **0.866** | 1.021 |
| Trained on | All 472,871 sessions | Sample of 8,000 sessions |
| Can assign a new session | Yes (distance to 4 centres) | Not directly |

**Agreement:** the ARI (Adjusted Rand Index) between the 2 partitions is **0.754**. In the cross table, all 1,487 sessions that Agglomerative puts in the mobile cluster belong to K-Means' mobile cluster. The two algorithms mostly disagree on sessions near a border: 266 desktop lander sessions and 137 mobile lander sessions go to the "home page" cluster in Agglomerative, and 260 "deep funnel" sessions go to the desktop lander cluster.

**Conclusion:** the two algorithms take different approaches but find the same 4 groups, which shows this is a real structure in the data. The team **chooses K-Means for deployment** because it scores better, runs on all the data and can assign new sessions. Agglomerative is used to validate the number of clusters through the dendrogram.

## 5.7. Decision support recommendations

Table: Recommended action for each cluster
| Cluster | Recommended action | Link to Chapter 4 |
|---|---|---|
| Paid ad → lander, mobile (20.4%) | Lower mobile ad bids, redesign the mobile lander | Questions 3, 5 |
| Paid ad → lander, desktop (42.6%) | Keep A/B testing landing pages, review weak nonbrand keywords | Questions 2, 4 |
| Home page / returning (21.9%) | No paid ads for existing customers, invest in email and brand | Questions 8, 9 |
| Deep funnel (15.1%) | Reduce cart drop-off, suggest the Mini Bear cross-sell | Questions 5, 10 |

**Limitations:** most features are 0/1, so the silhouette is only moderate (about 0.47). Agglomerative can only run on a sample. Clustering describes past behaviour; it does not predict whether a given session will buy.

# CHAPTER 6. CONCLUSION


## 6.1. Results

- **Data warehouse:** the `FuzzyFactoryDW` warehouse follows a snowflake schema with 1 fact table, `Fact_Session` (472,871 rows), and 9 dimension tables. It is loaded from a single flat dataset with SSIS (Multicast, Sort). All 22 reconciliation checks match the source data.
- **OLAP cube:** the `FuzzyFactory` cube on SSAS Multidimensional has 6 dimensions, 19 measures and 18 calculated members. Every ratio is computed as total/total.
- **Analysis:** 10 management questions are answered with 4 tools on the same cube (Cube Browser, MDX, Excel PivotTables, Power BI). All 4 tools return the same numbers, which match 10/10 the reference answers computed independently in Python.
- **Data mining:** sessions are clustered with K-Means and Agglomerative, giving 4 visitor groups. The 2 algorithms agree (ARI 0.754).

## 6.2. Key findings for decision makers

1. The business grows fast: 2014 revenue is 2.74 times 2013, and the conversion rate rose from 4.14% (2012) to 8.44% (Q1 2015). Revenue always peaks in November–December.
2. Paid ads still bring 80% of traffic, but the share of free channels grew from 0.9% to 23.2%. Returning visitors mostly come back through free channels.
3. Mobile converts about 3 times worse than desktop and loses visitors at every funnel step. This is the biggest area for improvement.
4. 63% of sessions are new visitors from ads who leave immediately without buying. The 15% of sessions that go deep into the funnel bring 87.5% of revenue.
5. Cross-selling lifted the average order value from about 52 USD before it started (Q3 2013) to about 64 USD. Mini Bear is the main cross-sell product.

## 6.3. Limitations

- The data covers only 3 years, and 2015 has only 2.5 months. There is no ad cost data, so channel ROI cannot be computed.
- The cube uses a single session-level fact table, so item-level analysis has to go through the Order Mix dimension.
- Agglomerative only runs on a sample. Most clustering features are 0/1, so cluster separation is moderate.
- The Power BI file uses a Live connection to the cube, so opening it requires rebuilding the warehouse and the cube by following the instructions in the repository.

## 6.4. Future work

- Add ad cost data to compute cost per acquisition (CPA) and ROI by campaign.
- Use incremental loads instead of full reloads, and schedule the SSIS package to run automatically.
- Assign a K-Means cluster to each new session on arrival to personalise landing pages and bids.

# REFERENCES

1. Maven Analytics. *Maven Fuzzy Factory (Toy Store E-Commerce Database)*. Maven Analytics Data Playground.
2. Microsoft. *SQL Server Integration Services documentation*. Microsoft Learn.
3. Microsoft. *Analysis Services Multidimensional and MDX reference*. Microsoft Learn.
4. Microsoft. *Power BI: Connect to SSAS multidimensional models*. Microsoft Learn.
5. Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
6. Virtanen, P. et al. (2020). SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python. *Nature Methods*, 17, 261–272.
7. Kimball, R. & Ross, M. (2013). *The Data Warehouse Toolkit* (3rd ed.). Wiley.


# APPENDIX. REPRODUCING THE PROJECT

The submission folder contains everything needed to rebuild the system on another machine. Each machine runs its own SQL Server and SSAS instance, so the warehouse and the cube are rebuilt rather than copied.

1. Install SQL Server 2022 (Database Engine and Analysis Services in Multidimensional mode), SSMS, Visual Studio with the Integration Services and Analysis Services extensions, Excel 365, Power BI Desktop and Python 3.11 with pandas, scikit-learn, scipy, matplotlib and pyodbc.
2. In SSMS, run `3_SSIS/sql/02_create_all.sql`. It creates the `FuzzyFactoryDW` database with its 10 empty tables and 9 foreign keys.
3. Run `python 3_SSIS/prep/clean_dataset.py`. It reads `2_Dataset/flat/FuzzyFactory_Raw.csv` and writes `3_SSIS/prep/output/FuzzyFactory_Clean.csv` (472,871 rows).
4. Open the SSIS solution in `3_SSIS/FuzzyFactory_SSIS`, point the Flat File Connection `FF_Clean` to the clean file (Locale English (United States)) and run `Load_FuzzyFactoryDW.dtsx`. All 5 tasks must turn green.
5. Run `3_SSIS/sql/03_checks.sql`. The result must be 22/22 PASS (472,871 sessions, 32,313 orders, revenue 1,938,509.75 USD).
6. Give the login `NT Service\MSSQLServerOLAPService` the `db_datareader` role on `FuzzyFactoryDW`. Open the SSAS project in `4_SSAS/FuzzyFactory_SSAS`, then Deploy and Process it to `localhost`. This creates the database `FuzzyFactory_SSAS` with the cube `FuzzyFactory`.
7. Run `4_SSAS/mdx/Q01.mdx` to `Q10.mdx` in SSMS (Analysis Services connection) and compare the results with the reference answers in `4_SSAS/mdx/expected/`.
8. Open `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` and choose Data → Refresh All. The ten sheets `Q01` to `Q10` read the cube on `localhost`.
9. Open `4_SSAS/PowerBI/FuzzyFactory.pbix`. The report connects live to the cube on `localhost` and shows the four pages of Chapter 4.
10. Open `5_DataMining/FuzzyFactory_Clustering.ipynb` and run all cells. The notebook reads the warehouse and reproduces the clusters and figures of Chapter 5 (ARI 0.754).
