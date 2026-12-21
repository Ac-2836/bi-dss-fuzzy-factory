# CHAPTER 4 (A's part). ANALYSING THE 10 QUESTIONS WITH MDX

> Draft by A (Khải Hưng) for part **c) MDX** of each question. B adds Power BI, Excel and the decision comments. Each MDX query is in `4_SSAS/mdx/Qxx.mdx` and runs in SSMS on the `FuzzyFactory` cube. The results of all 10 questions were compared with the reference answers in `4_SSAS/mdx/expected/`: **10/10 match**.

## Question 1. How do traffic, orders, conversion rate and revenue grow over time?

**c) MDX**

```sql
/* Q1. How do traffic, orders, conversion rate and revenue grow by Year -> Quarter?
   Technique: Calendar hierarchy, PARALLELPERIOD (same quarter of the previous year).
   Reference: expected/Q01_quarter.csv */
WITH MEMBER [Measures].[Revenue YoY] AS
    IIF( (PARALLELPERIOD([Date].[Calendar].[Year], 1, [Date].[Calendar].CurrentMember), [Measures].[Revenue]) = 0,
         NULL,
         [Measures].[Revenue]
           / (PARALLELPERIOD([Date].[Calendar].[Year], 1, [Date].[Calendar].CurrentMember), [Measures].[Revenue]) - 1 ),
    FORMAT_STRING = "Percent"
SELECT
    { [Measures].[Session Count], [Measures].[Is Order], [Measures].[Conversion Rate],
      [Measures].[Revenue], [Measures].[Revenue YoY] } ON COLUMNS,
    [Date].[Calendar].[Quarter].Members ON ROWS
FROM [FuzzyFactory]
```

*Technique:* the **Calendar** hierarchy goes from year down to quarter. The calculated member `Revenue YoY` uses `PARALLELPERIOD([Date].[Calendar].[Year], 1, CurrentMember)` to get **the same quarter of the previous year**, then computes the growth rate. The 2012 quarters have no previous year, so they return NULL.

![Q01 MDX](../images/C4_Q01_c_mdx.png)

*Figure 4.1c. MDX result of question 1 in SSMS.*

*Main result:* conversion rises steadily from 3.19% (2012-Q1) to 8.44% (2015-Q1). Each quarter of 2014 has 160% to 190% more revenue than the same quarter of 2013. 2015-Q1 is still up 78.4% on 2014-Q1.

## Question 2. Which channel performs best when drilling Channel Group → Source → Campaign?

**c) MDX**

```sql
/* Q2. Which channel performs best when drilling Channel Group -> Source -> Campaign?
   Technique: DESCENDANTS down to the Campaign level, ORDER descending by Conversion Rate (BDESC: ignore the parent level).
   Reference: expected/Q02_campaign.csv */
WITH MEMBER [Measures].[Source] AS [Channel].[Channel Hierarchy].CurrentMember.Parent.Name
     MEMBER [Measures].[Channel Group] AS [Channel].[Channel Hierarchy].CurrentMember.Parent.Parent.Name
SELECT
    { [Measures].[Session Count], [Measures].[Is Order], [Measures].[Conversion Rate],
      [Measures].[Revenue per Session], [Measures].[Bounce Rate], [Measures].[Revenue],
      [Measures].[Source], [Measures].[Channel Group] } ON COLUMNS,
    ORDER( DESCENDANTS([Channel].[Channel Hierarchy].[All], [Channel].[Channel Hierarchy].[Campaign]),
           [Measures].[Conversion Rate], BDESC ) ON ROWS
FROM [FuzzyFactory]
```

*Technique:* `DESCENDANTS(..., [Campaign])` returns all 9 campaigns at the leaf level. `ORDER(..., BDESC)` sorts by Conversion Rate in descending order and ignores the parent–child order (B = break hierarchy). The two calculated members `Source` and `Channel Group` get the parent names with `CurrentMember.Parent.Name`, to tell apart campaigns with the same name (brand, organic).

![Q02 MDX](../images/C4_Q02_c_mdx.png)

*Figure 4.2c. MDX result of question 2 in SSMS.*

*Main result:* among paid campaigns, bsearch brand is the best (8.86%, 5.45 USD per session). gsearch nonbrand brings 282,706 sessions (59.8% of traffic) and 1,124,414.21 USD but converts at only 6.66%. socialbook pilot is almost useless: 1.08% conversion, 87.07% bounce, 0.73 USD per session.

## Question 3. For the largest channel (gsearch nonbrand), how does the conversion gap between desktop and mobile change by quarter?

**c) MDX**

```sql
/* Q3. For the largest channel (gsearch nonbrand), how does the desktop vs mobile conversion gap change by quarter?
   Technique: WHERE slicer on the campaign, CROSSJOIN of measures x devices on columns.
   Reference: expected/Q03_gsearch_nonbrand_device_quarter.csv */
SELECT
    CROSSJOIN( { [Measures].[Session Count], [Measures].[Is Order], [Measures].[Conversion Rate] },
               [Device].[Device Type].[Device Type].Members ) ON COLUMNS,
    [Date].[Calendar].[Quarter].Members ON ROWS
FROM [FuzzyFactory]
WHERE ( [Channel].[Channel Hierarchy].[Paid Search].[gsearch].[nonbrand] )
```

*Technique:* the `WHERE` clause uses the gsearch nonbrand campaign as a slicer, so every cell is computed on this campaign only. `CROSSJOIN` of measures with devices on the column axis puts desktop and mobile side by side.

![Q03 MDX](../images/C4_Q03_c_mdx.png)

*Figure 4.3c. MDX result of question 3 in SSMS.*

*Main result:* desktop rises from 4.43% (2012-Q1) to 10.68% (2015-Q1), while mobile only goes from 1.38% to 3.74%. The gap widens from 3.1 to 6.9 percentage points, so bids should be set separately by device.

## Question 4. Within the same channel, device and period, which landing page wins each A/B test?

**c) MDX**

```sql
/* Q4. Within the same channel (gsearch nonbrand), device and quarter, which landing page wins each A/B test?
   Technique: slicer on the campaign, NON EMPTY CROSSJOIN of quarter x device x landing page.
   Reference: expected/Q04_gsearch_nonbrand_quarter_device_landing.csv */
SELECT
    { [Measures].[Session Count], [Measures].[Bounce Rate], [Measures].[Conversion Rate] } ON COLUMNS,
    NON EMPTY CROSSJOIN( [Date].[Calendar].[Quarter].Members,
                         [Device].[Device Type].[Device Type].Members,
                         [Landing Page].[Landing Url].[Landing Url].Members ) ON ROWS
FROM [FuzzyFactory]
WHERE ( [Channel].[Channel Hierarchy].[Paid Search].[gsearch].[nonbrand] )
```

*Technique:* `NON EMPTY CROSSJOIN` of 3 sets (quarter × device × landing page) keeps only the combinations that have sessions, that is, the pages actually live in each quarter. The slicer fixes the channel so the comparison is fair.

![Q04 MDX](../images/C4_Q04_c_mdx.png)

*Figure 4.4c. MDX result of question 4 in SSMS.*

![Q04 MDX](../images/C4_Q04_c2_mdx.png)

*Figure 4.4c (continued). MDX result of question 4 in SSMS.*

*Main result:* the new page wins every test: in 2012-Q2 on desktop, /lander-1 converts at 4.32% against 3.67% for /home. In 2013-Q1, /lander-2 reaches 7.65% against 6.69% for /lander-1. In 2014-Q3, /lander-5 reaches 10.34% (bounce 34.81%) against 8.27% for /lander-2 (bounce 42.42%). /lander-3 ran only for mobile, so its low conversion (about 3.5%) comes from the device, not the page.

## Question 5. Where does the purchase funnel lose the most visitors, and how do desktop and mobile differ?

**c) MDX**

```sql
/* Q5. Where does the purchase funnel lose the most visitors, and how do desktop and mobile differ?
   Technique: step-rate calculated members (Step: ...) defined in the cube's MDX Script.
   Reference: expected/Q05_funnel_device.csv */
SELECT
    { [Measures].[Session Count], [Measures].[Reached Products], [Measures].[Reached Product Page],
      [Measures].[Reached Cart], [Measures].[Reached Shipping], [Measures].[Reached Billing], [Measures].[Is Order],
      [Measures].[Step: Products Rate], [Measures].[Step: Product Page Rate], [Measures].[Step: Cart Rate],
      [Measures].[Step: Shipping Rate], [Measures].[Step: Billing Rate], [Measures].[Step: Order Rate] } ON COLUMNS,
    [Device].[Device Type].[Device Type].Members ON ROWS
FROM [FuzzyFactory]
```

*Technique:* the step rates are calculated members already defined in the cube's MDX Script (Chapter 3), so the query only lists measures. Each rate is the number of sessions reaching the next step divided by the number reaching the previous step.

![Q05 MDX](../images/C4_Q05_c_mdx.png)

*Figure 4.5c. MDX result of question 5 in SSMS.*

*Main result:* on both devices the biggest drop is from the product page to the cart (desktop 46.05%, mobile 42.12%). Mobile is worse than desktop at every step, most of all at the step into the product page (68.21% against 84.86%).

## Question 6. Which primary product drives revenue, gross profit and gross margin?

**c) MDX**

```sql
/* Q6. Which primary product drives revenue, gross profit and gross margin?
   Technique: TOPCOUNT by Revenue, revenue-share calculated member, FORMAT_STRING.
   Reference: expected/Q06_primary_product_total.csv */
WITH MEMBER [Measures].[Revenue Share] AS
    [Measures].[Revenue] / ([Measures].[Revenue], [Order Mix].[Primary Product].[All]),
    FORMAT_STRING = "Percent"
SELECT
    { [Measures].[Is Order], [Measures].[Revenue], [Measures].[Gross Profit],
      [Measures].[Gross Margin %], [Measures].[Revenue Share] } ON COLUMNS,
    TOPCOUNT( [Order Mix].[Primary Product].[Primary Product].Members, 4, [Measures].[Revenue] ) ON ROWS
FROM [FuzzyFactory]
```

*Technique:* `TOPCOUNT(..., 4, [Revenue])` returns the 4 products with the highest revenue (leaving out the No Order row). The calculated member `Revenue Share` divides the product's revenue by the revenue of `[Primary Product].[All]`.

![Q06 MDX](../images/C4_Q06_c_mdx.png)

*Figure 4.6c. MDX result of question 6 in SSMS.*

*Main result:* Mr. Fuzzy brings 73.24% of revenue (1,419,767.82) but has the lowest gross margin (61.98%). Sugar Panda and Mini Bear reach about 67.7–67.9%.

## Question 7. How does each product's refund rate move by quarter? Which quarters are abnormal?

**c) MDX**

```sql
/* Q7. How does each product's refund rate move by quarter? Which quarters are abnormal (> 8%)?
   Technique: FILTER on a CROSSJOIN of product x quarter.
   Reference: expected/Q07_quarters_over_8pct.csv (full series: Q07_primary_refund_quarter.csv) */
SELECT
    { [Measures].[Is Order], [Measures].[Primary Refund Items], [Measures].[Primary Refund Rate] } ON COLUMNS,
    FILTER( CROSSJOIN( [Order Mix].[Primary Product].[Primary Product].Members,
                       [Date].[Calendar].[Quarter].Members ),
            [Measures].[Primary Refund Rate] > 0.08 ) ON ROWS
FROM [FuzzyFactory]
```

*Technique:* `FILTER` on the `CROSSJOIN` of product × quarter keeps the pairs whose Primary Refund Rate is above 8%. Empty cells (products not yet launched) drop out by themselves because NULL is not greater than 0.08.

![Q07 MDX](../images/C4_Q07_c_mdx.png)

*Figure 4.7c. MDX result of question 7 in SSMS.*

*Main result:* there are 4 abnormal quarters: Mr. Fuzzy in 2012-Q3 (8.33%) and above all **2014-Q3 (10.61%, 310 refunded items)**; Sugar Panda in 2013-Q4 (9.00%, its launch quarter) and 2014-Q1 (8.42%).

## Question 8. Which channels do returning visitors come from, and how much better do they convert than new visitors?

**c) MDX**

```sql
/* Q8. Which channels do returning visitors come from, and how much better do they convert than new visitors?
   Technique: CROSSJOIN of visitor type x channel group; Session Share = share within each visitor type.
   Reference: expected/Q08_visitor_channel.csv */
SELECT
    { [Measures].[Session Count], [Measures].[Session Share], [Measures].[Is Order], [Measures].[Conversion Rate] } ON COLUMNS,
    NON EMPTY CROSSJOIN( [Visitor Type].[Visitor Type].[Visitor Type].Members,
               [Channel].[Channel Hierarchy].[Channel Group].Members ) ON ROWS
FROM [FuzzyFactory]
```

*Technique:* `CROSSJOIN` of visitor type with channel group. The `Session Share` measure divides by the total of `[Channel].[All]` while keeping the current visitor type, so it gives the channel share **within each visitor type**. `NON EMPTY` removes the Repeat × Paid Social combination, which has no sessions.

![Q08 MDX](../images/C4_Q08_c_mdx.png)

*Figure 4.8c. MDX result of question 8 in SSMS.*

*Main result:* new visitors come mostly from ads (Paid Search 89.43%). 66.6% of returning visitors come through free channels (Organic 34.51%, Direct 32.10%). Returning visitors convert better in every channel, for example 8.16% against 6.72% in Paid Search.

## Question 9. Is the business becoming less dependent on paid ads?

**c) MDX**

```sql
/* Q9. Is the business becoming less dependent on paid ads? How does the channel mix change by quarter?
   Technique: share of the total ([Channel].[All]), plus a "Free" calculated member on the Channel dimension.
   Reference: expected/Q09_channel_share_quarter.csv */
WITH MEMBER [Channel].[Channel Hierarchy].[All].[Free (Organic + Direct)] AS
    [Channel].[Channel Hierarchy].[Organic Search] + [Channel].[Channel Hierarchy].[Direct Type-in]
SELECT
    { [Channel].[Channel Hierarchy].[Direct Type-in], [Channel].[Channel Hierarchy].[Organic Search],
      [Channel].[Channel Hierarchy].[Paid Search], [Channel].[Channel Hierarchy].[Paid Social],
      [Channel].[Channel Hierarchy].[All].[Free (Organic + Direct)] } ON COLUMNS,
    [Date].[Calendar].[Quarter].Members ON ROWS
FROM [FuzzyFactory]
WHERE ( [Measures].[Session Share] )
```

*Technique:* the calculated member `[Free (Organic + Direct)]` is defined **on the Channel dimension** and adds up the two free channel groups. Because the groups share the same denominator, adding their shares gives the share of their total. The measure goes in the `WHERE` clause.

![Q09 MDX](../images/C4_Q09_c_mdx.png)

*Figure 4.9c. MDX result of question 9 in SSMS.*

*Main result:* Paid Search falls from 99.10% (2012-Q1) to 76.77% (2015-Q1). Free channels grow from 0.90% to 23.23%.

## Question 10. Which primary product pulls which cross-sell product?

**c) MDX**

```sql
/* Q10. Which primary product pulls which cross-sell product? (order count matrix Primary x Cross-sell)
   Technique: two attributes of the same Order Mix dimension on two axes, NON EMPTY.
   Reference: expected/Q10_primary_x_crosssell_orders.csv (Cross-sell Rate, AOV by quarter: Q10_crosssell_quarter.csv) */
SELECT
    NON EMPTY [Order Mix].[Cross Sell Product].Members ON COLUMNS,
    EXCEPT( [Order Mix].[Primary Product].Members, { [Order Mix].[Primary Product].&[0] } ) ON ROWS   -- drop the No Order row
FROM [FuzzyFactory]
WHERE ( [Measures].[Is Order] )
```

*Technique:* two attributes of the same Order Mix dimension on two axes form a matrix. SSAS keeps only the combinations that really exist (auto-exists). `EXCEPT` removes the No Order row. `NON EMPTY` removes empty columns.

![Q10 MDX](../images/C4_Q10_c_mdx.png)

*Figure 4.10c. MDX result of question 10 in SSMS.*

*Main result:* 24,601 of the 32,313 orders (76.1%) have no cross-sell item. The most common pair is Mr. Fuzzy + Mini Bear (3,126 orders). Mini Bear is the primary product of only 581 orders but is cross-sold 4,437 times, so it is a product made for cross-selling.
