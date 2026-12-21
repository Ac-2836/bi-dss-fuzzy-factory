# Reference answers for the 10 questions (B1c)

Computed with pandas straight from the dataset `FuzzyFactory_Clean.csv`, **without SSIS or SSAS**, to give an independent check for the cube (B8), MDX, Excel and Power BI.
The script rebuilds `Fact_Session` exactly as specified in `3_SSIS/sql/00_design.md` (channel rules D5, funnel flags, OrderMix, refunds split by role). Every ratio is total/total (D6).

```powershell
python 4_SSAS/mdx/expected/build_expected.py   # about 5 seconds, rewrites every CSV in this folder
```

## Reconciliation (`00_reconcile.csv`): 15/15 PASS

Sessions 472,871 · Pageviews 1,188,124 · Bounce 211,640 · Orders 32,313 · Items 40,025 · Revenue 1,938,509.75 · COGS 722,370.25 · Refunds 1,731 items / 85,338.69 · 1,096 days · Channels 4/6/9 · OrderMix 17 · Conversion 6.83%.

## Answer files and key figures

Column names follow the measure names in `00_design.md` without spaces (for example `ConversionRate` = *Conversion Rate*). Ratios are stored as decimals (0.0683 = 6.83%).

| Question | Files | Figures to check against |
|---|---|---|
| Q1 | `Q01_year`, `Q01_quarter`, `Q01_month` | Conversion 4.14% (2012) → 8.44% (2015). 2014 revenue = 1,075,612.19, 2.74 times 2013. Peak months: 11/2012, 12/2013, 12/2014. 2015 has only 2.5 months |
| Q2 | `Q02_channel_group`, `Q02_source`, `Q02_campaign` | Paid Search bsearch brand 8.86% (best among paid campaigns; Organic bsearch is higher still at 9.05%). socialbook pilot 1.08%, bounce 87.07% |
| Q3 | `Q03_gsearch_nonbrand_device_quarter` | 2015-Q1: desktop 10.68%, mobile 3.74% |
| Q4 | `Q04_gsearch_nonbrand_quarter_device_landing`, `Q04_landing_device_all` | gsearch nonbrand, desktop, 2014-Q3: lander-5 10.34% vs lander-2 8.27%. 2012-Q3 desktop: lander-1 4.73% vs /home 4.28%. /lander-3 is mobile only (79,000 sessions) |
| Q5 | `Q05_funnel_device` | Cumulative, mobile: 47.2% → 32.2% → 13.6% → 8.1% → 5.7% → 3.1%. Desktop: 58.8% → 49.9% → 23.0% → 16.1% → 13.4% → 8.5% |
| Q6 | `Q06_primary_product_total`, `Q06_primary_product_year` | Mr. Fuzzy 73.2% of revenue, margin 62.0%. Sugar Panda 67.7%, Mini Bear 67.9% |
| Q7 | `Q07_primary_refund_quarter`, `Q07_quarters_over_8pct` | 4 quarters above 8%: Mr. Fuzzy 2012-Q3 8.33%, **2014-Q3 10.61%**; Sugar Panda 2013-Q4 9.00%, 2014-Q1 8.42% |
| Q8 | `Q08_visitor_channel`, `Q08_visitor_total` | Repeat: 66.6% of sessions from free channels (Organic 34.5% + Direct 32.1%); New: 7.9%. Conversion Repeat 7.83% vs New 6.64% |
| Q9 | `Q09_channel_share_quarter`, `Q09_channel_sessions_quarter` | Paid Search 99.1% (2012-Q1) → 76.8% (2015-Q1). Free channels 0.9% → 23.2% |
| Q10 | `Q10_crosssell_quarter`, `Q10_primary_x_crosssell_orders`, `Q10_items_by_role` | Cross-sell starts in 2013-Q4 (6.1%), steady at 33.7–36.0% from 2014-Q2. AOV 49.99 → peak 64.49 (2014-Q3). Mr. Fuzzy + Mini Bear = 3,126 orders. Mini Bear: 581 primary items, 4,437 cross-sell items |

**Note when checking the cube:** revenue and refunds are dated by the **session** date (237 orders were placed after midnight, so their order date differs from the session date). Q6, Q7 and Q10 use the Order Mix → Primary Product branch, so the whole order's revenue is credited to the primary product.
