# Power BI guide for the 10 questions (B10)

**Deliverable:** `4_SSAS/PowerBI/FuzzyFactory.pbix` with 4 pages. Take 1 tightly cropped screenshot per question and save it as `1_Report/images/C4_Qxx_b_powerbi.png`. Also take 1 full-page screenshot per page, `C4_PBI_page1.png` … `C4_PBI_page4.png`, for the video and the appendix.
**Before you start:** the cube is deployed on your machine. Every number must match `4_SSAS/mdx/expected/`.

## 1. Connect

1. Open Power BI Desktop → **Get data → Analysis Services**.
2. Server: `localhost`, Database: `FuzzyFactory_SSAS`. Choose **Connect live** → OK → pick the `FuzzyFactory` cube.
3. The Data pane on the right shows the measure groups and the dimensions (Date, Channel, Device, Landing Page, Order Mix, Visitor Type).

**About the Live connection:** you cannot create new DAX measures, every ratio comes from the cube (Conversion Rate, Bounce Rate…). That is a good thing: the numbers in Power BI are guaranteed to match MDX and Excel.

## 2. Three shared slicers

On page 1, add 3 slicers: `Date › Year`, `Device › Device Type`, `Channel › Channel Group`. Then go to **View → Sync slicers** and tick all 4 pages so the slicers stay in sync across pages.
**When you take the screenshot for a question, leave the slicers on All**, except where the tables below give a visual-level filter.

Visual-level filter: select the visual → **Filters → Filters on this visual** → drag in the field → tick the values.

**Filtering on gsearch nonbrand (Q3, Q4):** set 3 filters together: `Channel Group` = Paid Search, `Source` = gsearch, `Campaign` = nonbrand. All 3 are needed because `gsearch` exists under both Paid Search and Organic Search, and `nonbrand` exists under both gsearch and bsearch. If the list shows `nonbrand` twice, tick both: the other 2 filters already narrow it to a single campaign. Check: with no device filter, Session Count must be 282,706.

## 3. The 4 pages

### Page 1: Growth overview

| Question | Visual | Setup | Check |
|---|---|---|---|
| Q1 | 4 **Cards** | Session Count · Is Order · Revenue · Conversion Rate | 472,871 · 32,313 · 1,938,509.75 · 6.83% |
| Q1 | **Line and clustered column chart** | X-axis: `Date › Calendar` (use the double arrow to drill Year → Quarter → Month). Column y-axis: Revenue. Line y-axis: Conversion Rate | 2014 revenue = 1,075,612.19. Peak in December 2014 |

### Page 2: Marketing performance

| Question | Visual | Setup | Check |
|---|---|---|---|
| Q2 | **Matrix** | Rows: `Channel › Channel Hierarchy` (click + to expand to Campaign). Values: Session Count, Conversion Rate, Revenue per Session, Bounce Rate. Conditional formatting: background colour on Conversion Rate | bsearch brand 8.86%, socialbook pilot 1.08% |
| Q3 | **Clustered column chart** | X-axis: `Date › Quarter`. Legend: Device Type. Y-axis: Conversion Rate. Filter on this visual: gsearch nonbrand (see section 2) | 2015-Q1: desktop 10.68%, mobile 3.74% |
| Q8 | **100% stacked bar chart** | Y-axis: Visitor Type. Legend: Channel Group. X-axis: Session Count. Add a small **Clustered bar**: Visitor Type × Conversion Rate | Repeat: Organic + Direct ≈ 66.6%; New ≈ 7.9% |
| Q9 | **100% stacked area chart** | X-axis: `Date › Quarter`. Legend: Channel Group. Y-axis: Session Count | Paid Search 99.1% (2012-Q1) → 76.8% (2015-Q1) |

### Page 3: On-site behaviour

| Question | Visual | Setup | Check |
|---|---|---|---|
| Q4 | **Matrix** | Rows: `Date › Quarter`. Columns: `Landing Url`. Values: Conversion Rate (conditional formatting as background colour). Filter on this visual: gsearch nonbrand (see section 2), Device Type = desktop | 2014-Q3: lander-5 10.34%, lander-2 8.27% |
| Q5 | **Funnel** (2 of them, side by side) | No Category. Values in this order: Session Count, Reached Products, Reached Product Page, Reached Cart, Reached Shipping, Reached Billing, Is Order. Left visual filtered on Device Type = desktop, right visual on mobile | Mobile: 145,844 → 68,906 → 47,000 → 19,798 → 11,792 → 8,336 → 4,508 |

### Page 4: Products and quality

| Question | Visual | Setup | Check |
|---|---|---|---|
| Q6 | **Line and clustered column chart** | X-axis: `Order Mix › Primary Product`. Columns: Revenue, Gross Profit. Line: Gross Margin %. Filter on this visual: remove `No Order` | Mr. Fuzzy 1,419,767.82 USD, margin 62.0% |
| Q7 | **Line chart** | X-axis: `Date › Quarter`. Legend: Primary Product (remove No Order). Y-axis: Primary Refund Rate. Analytics pane (magnifier) → **Constant line** = 0.08, named "8% threshold" | Mr. Fuzzy 2014-Q3 = 10.61% |
| Q10 | **Matrix** + **Line and clustered column** | Matrix: Rows Primary Product, Columns Cross Sell Product, Values Is Order (remove No Order). Combo: X-axis Quarter, Column AOV, Line Cross-sell Rate | Mr. Fuzzy + Mini Bear = 3,126 orders. AOV 2014-Q3 = 64.49 |

## 4. Finishing

- Give every visual a title that starts with the question code, for example `Q3. gsearch nonbrand conversion by device`.
- Use one theme for the whole file: **View → Themes**.
- Save as `4_SSAS/PowerBI/FuzzyFactory.pbix`. Commit: `git add 4_SSAS/PowerBI 1_Report/images` → `git commit -m "[B] B10: Power BI, 4 pages"` → `git push`.
- The .pbix uses a Live connection, so a machine without the cube cannot load its data. Screenshots and the video are the main evidence.
