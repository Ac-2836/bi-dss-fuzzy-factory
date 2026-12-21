# CHAPTER 3. SNOWFLAKE SCHEMA AND BUILDING THE CUBE

> Draft by A (Khải Hưng). B assembles it into the docx.

## 3.1. Snowflake schema

The warehouse has **one fact table**, `Fact_Session` (one row per session), and 9 dimension tables. Two branches are normalised into a snowflake because they are strict hierarchies (each child has exactly one parent):

- **Channel:** `Dim_Campaign → Dim_Source → Dim_ChannelGroup` (9 → 6 → 4). Source names repeat across branches (paid gsearch and organic gsearch are 2 different rows), so each level has its own key.
- **Product:** `Dim_OrderMix → Dim_Product` (17 → 5). Order Mix keeps the cross-sell product of every order without a second fact table.

The other four dimensions are flat: `Dim_Date`, `Dim_Device`, `Dim_VisitorType`, `Dim_LandingPage`.

![Snowflake](../images/C3_01_snowflake.png)

*Figure 3.1. Snowflake schema of the FuzzyFactoryDW warehouse (arrows go from foreign key to primary key).*

## 3.2. SSAS project

Analysis Services **Multidimensional** project: `4_SSAS/FuzzyFactory_SSAS/` (open `FuzzyFactory_SSAS.slnx`). Deployed to `localhost`, database `FuzzyFactory_SSAS`, cube `FuzzyFactory`.

### 3.2.1. Data Source and Data Source View

- **Data Source `FuzzyFactoryDW`:** provider Microsoft OLE DB Driver for SQL Server (MSOLEDBSQL), `localhost`, Windows Authentication. Impersonation: **Use the service account**. The SSAS service account (`NT Service\MSSQLServerOLAPService`) has a login and the `db_datareader` role on `FuzzyFactoryDW`, so that Process can read the data.
- **Data Source View `FuzzyFactoryDW`:** 10 tables and 9 relationships, matching the foreign keys of the warehouse: 6 from Fact_Session to the dimensions, plus 3 snowflake relationships (Campaign → Source, Source → ChannelGroup, OrderMix → Product).

### 3.2.2. Dimensions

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
