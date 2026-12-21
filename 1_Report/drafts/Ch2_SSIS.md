# CHAPTER 2. SELECTING AND LOADING DATA INTO THE WAREHOUSE WITH SSIS

> Draft by A (Khải Hưng). B assembles it into the docx. Figures are in `1_Report/images/`.

## 2.1. ETL principles

The team follows the lecturer's ETL requirements:

1. **SSIS does as little processing as possible.** The input dataset is already flat and clean, so the package only reads the file, splits it into tables and loads them into the warehouse. There is no transformation step in the package.
2. **No staging tables** and **no drop/create of tables inside the package.** The warehouse is created **once** with the script `3_SSIS/sql/02_create_all.sql`, run in SSMS. The package never creates or drops a table. Its first task only deletes the old **data** (`DELETE` statements) so that it can be run again and again.
3. **No Lookup.** The package only uses the components from the lab sessions: **Flat File Source, Multicast, Sort, OLE DB Destination**.

Overall data flow:

![Data flow](../images/C2_01_etl_flow.png)

*Figure 2.1. Data flow from the dataset to the warehouse, the cube and the reports.*

## 2.2. The dataset

The input of the project is **a single flat file**, `FuzzyFactory_Clean.csv` (section 1.3), compiled from the Maven Fuzzy Factory online sales data (a teddy bear store, 19/03/2012 → 19/03/2015).

| Property | Value |
|---|---|
| Rows | 472,871; each row is **1 session** (1 website visit) |
| Columns | 59: the first 26 are the session's keys and measures, the other 33 are descriptive attributes |
| Format | CSV, UTF-8, comma-separated, header row, decimal point, dates as `yyyy-mm-dd` |
| Empty cells | Only `LaunchDate` for sessions without an order (no product attached) |

The team chose **the session as the grain** (table `Fact_Session`) so that both marketing (channel, landing page, device) and the conversion funnel can be analysed, rather than sales alone as with an order grain. 93% of sessions do not buy anything, and these are exactly the sessions that show where visitors leave.

## 2.3. Column meanings

### 2.3.1. Session keys and measures (first 26 columns)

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

Each session belongs to exactly one of 9 campaigns, in a 3-level hierarchy **channel group → source → campaign**:

| Channel group | Source | Campaign | Meaning |
|---|---|---|---|
| Paid Search | gsearch, bsearch | brand, nonbrand | Search engine ads |
| Paid Social | socialbook | pilot, desktop_targeted | Social media ads |
| Organic Search | gsearch, bsearch | organic | Visitor found the site without an ad |
| Direct Type-in | direct | direct | Visitor typed the website address |

There are 4 channel groups, 6 sources and 9 campaigns. The `AdContent` column is the ad creative (for example `g_ad_1`). It is 1:1 with the campaign, so it is an attribute of Campaign rather than a separate level. `gsearch` appears under both Paid Search and Organic Search, so these are 2 different sources.

### 2.3.3. Funnel flags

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

| Data Flow | Structure | Sort branch → target table |
|---|---|---|
| LOAD DIM LEVEL 1 | Flat File Source → **Multicast** → 6 **Sort** branches | DateKey → Dim_Date · DeviceKey → Dim_Device · VisitorTypeKey → Dim_VisitorType · LandingPageKey → Dim_LandingPage · ChannelGroupKey → Dim_ChannelGroup · PrimaryProductKey → Dim_Product |
| LOAD DIM LEVEL 2 | Flat File Source → **Multicast** → 2 **Sort** branches | SourceKey → Dim_Source · OrderMixKey → Dim_OrderMix |
| LOAD DIM LEVEL 3 | Flat File Source → **Sort** | CampaignKey → Dim_Campaign |
| LOAD FACT | Flat File Source → OLE DB Destination | First 26 columns → Fact_Session |

Role of each component:

- **Flat File Source** reads 472,871 rows. In the Dim_Product branch, *Retain null values* is on to keep the empty `LaunchDate` of the No Order row.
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
