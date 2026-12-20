# Excel PivotTable guide for the 10 questions (B9b)

**Deliverable:** `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx` with 10 sheets `Q01`…`Q10`. Take 1 screenshot per sheet and save it as `1_Report/images/C4_Qxx_d_excel.png`.
**Before you start:** the `FuzzyFactory` cube is deployed and processed on your machine (milestone S2). The numbers to check against are in `4_SSAS/mdx/expected/` (see the `README.md` there).

## 1. Connect once

1. Open Excel, choose Blank workbook.
2. **Data → Get Data → From Database → From Analysis Services.**
3. Server name: `localhost`. Log on credentials: **Use Windows Authentication**. Click Next.
4. Choose database `FuzzyFactory_SSAS`, cube `FuzzyFactory`. Click Next, then Finish.
5. Choose **PivotTable Report**, put it on a **New worksheet**, click OK. Rename the sheet to `Q01`.
6. For the next questions: **Data → Existing Connections** → choose the `localhost FuzzyFactory_SSAS FuzzyFactory` connection → PivotTable Report → New worksheet. All sheets share 1 connection.

**General tips:**
- In PivotTable Fields, base measures are in the **Fact Session** group (Σ), and the ratios (Conversion Rate…) are in the **Values** group. Dimensions are listed below them.
- Drag the **hierarchy** (the multi-level icon, for example `Calendar`, `Channel Hierarchy`) so you can drill down with the + button.
- Number format: right-click a column → Value Field Settings → Number Format. The cube usually formats % and $ already.
- Remove the `No Order` row: click the filter arrow on Row Labels and untick `No Order`.
- Screenshot: `Win + Shift + S`, crop tightly around the pivot, paste into Paint and save under the exact file name.

## 2. Layout per question

| Sheet | Filters | Rows | Columns | Values | Check (expected) |
|---|---|---|---|---|---|
| Q01 | — | `Date › Calendar` (expand Year → Quarter) | — | Session Count, Is Order, Conversion Rate, Revenue | `Q01_year`: 2014 Revenue 1,075,612.19, 2015 Conversion = 8.44% |
| Q02 | — | `Channel › Channel Hierarchy` (expand to Campaign) | — | Session Count, Conversion Rate, Revenue per Session, Bounce Rate | `Q02_campaign`: bsearch brand 8.86%, socialbook pilot 1.08% |
| Q03 | `Channel Hierarchy` = Paid Search › gsearch › nonbrand | `Date › Calendar` › Quarter | `Device › Device Type` | Conversion Rate | 2015-Q1 desktop 10.68%, mobile 3.74% |
| Q04 | `Channel Hierarchy` = gsearch nonbrand; `Device Type` = desktop | `Date › Calendar` › Quarter | `Landing Page › Landing Url` | Conversion Rate (add Bounce Rate if there is room) | 2014-Q3: lander-5 10.34%, lander-2 8.27% |
| Q05 | — | `Device Type` | — | Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order, plus the 6 `Step: … Rate` measures | Mobile Step: Cart Rate = 42.1% |
| Q06 | `Year` (leave All, add one year if you like) | `Order Mix › Primary Product` (remove No Order) | — | Is Order, Revenue, Gross Profit, Gross Margin % | Mr. Fuzzy margin 62.0%, Sugar Panda 67.7% |
| Q07 | — | `Date › Calendar` › Quarter | `Order Mix › Primary Product` (remove No Order) | Primary Refund Rate | Mr. Fuzzy 2014-Q3 = 10.61% |
| Q08 | — | `Visitor Type` | `Channel › Channel Group` | Session Count with **Show Values As → % of Row Total**; add a small pivot: Rows `Visitor Type`, Values Conversion Rate | Repeat: Organic 34.5% + Direct 32.1%; Conversion Repeat 7.83%, New 6.64% |
| Q09 | — | `Date › Calendar` › Quarter | `Channel › Channel Group` | Session Count, **Show Values As → % of Row Total** | Paid Search 99.1% (2012-Q1) → 76.8% (2015-Q1) |
| Q10 | — | `Order Mix › Primary Product` (remove No Order) | `Order Mix › Cross Sell Product` | Is Order. Add a second pivot below: Rows `Calendar` › Quarter, Values Cross-sell Rate, AOV | Mr. Fuzzy + Mini Bear = 3,126 orders; AOV 2014-Q3 = 64.49 |

**Filtering on one campaign (Q03, Q04):** drag `Channel Hierarchy` to Filters → click the arrow → tick **Select Multiple Items** → untick All → expand Paid Search → gsearch → tick `nonbrand`.

**"% of Row Total" for Q08 and Q09:** in the Values area, click the arrow on Session Count → Value Field Settings → **Show Values As** tab → `% of Row Total`. Each row then adds up to 100%, which is what a share means.

## 3. Checks before submitting

- Every sheet shows **exactly** the number in the "Check" column. If it does not, check the filters first.
- Save: **File → Save As** → `4_SSAS/Excel/FuzzyFactory_Pivot.xlsx`.
- Commit: `git add 4_SSAS/Excel 1_Report/images` → `git commit -m "[B] B9b: Excel pivots for the 10 questions"` → `git push`.
