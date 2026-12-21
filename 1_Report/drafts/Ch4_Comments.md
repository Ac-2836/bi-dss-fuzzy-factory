# CHAPTER 4 (B's part). FINDINGS AND RECOMMENDED DECISIONS FOR THE 10 QUESTIONS

> Draft by B. When assembling Chapter 4, each question has: **b) Power BI**, **c) MDX** (A's draft in `Ch4_Browser_MDX.md`), **d) Excel**, then the **Findings** paragraph below. Figures come from `4_SSAS/mdx/expected/` (matched against the cube 10/10). Each paragraph is about 4–6 sentences to keep the budget of about 4 pages per question.

## Question 1. Growth over time

The business grows very fast: revenue reached 393,248 USD in 2013 and 1,075,612 USD in 2014 (2.74 times). Growth comes from both traffic (2014 sessions are 2.07 times 2013) and quality, as the conversion rate rose steadily from 4.14% (2012) to 6.60% (2013), 7.22% (2014) and 8.44% (Q1 2015). Every year, revenue peaks in November–December (November 2012, December 2013, December 2014). 2015 only has data up to 19/03, so it cannot be compared as a full year; quarter on quarter, Q1 2015 is still 78.4% above Q1 2014.
**Decision:** build stock and raise the ad budget from mid-November. The size of the uplift can be read from the November–December months of previous years (Q1).

## Question 2. Channel performance

Paid Search brings 80.1% of traffic (378,858 sessions) and 79.7% of revenue, but its conversion rate (6.82%) is lower than the two free channels, Organic Search (7.51%) and Direct Type-in (7.15%). At campaign level, bsearch brand is the best campaign **among paid campaigns** (8.86%, 5.45 USD per session). gsearch nonbrand is the largest campaign (282,706 sessions, 59.8% of traffic) with 6.66% conversion. Paid Social is the weakest: socialbook pilot converts only 1.08%, with 87.07% bounce, and each session brings 0.73 USD, less than a fifth of the average.
**Decision:** stop socialbook pilot, keep desktop_targeted as a test (5.15%), and give brand campaigns priority in the budget.

## Question 3. gsearch nonbrand by device

On the largest campaign, desktop converts 2.5 to 4.3 times better than mobile in every quarter. Over 3 years, desktop conversion rose from 4.43% (Q1 2012) to 10.68% (Q1 2015), while mobile only went from 1.38% to 3.74%. The absolute gap therefore widened from 3.1 to 6.9 percentage points. Since Q2 2014 mobile has almost stopped improving (3.5–3.9%), while desktop keeps rising.
**Decision:** bid by device: raise desktop bids and lower mobile bids until the mobile experience improves (see Question 5).

## Question 4. Landing page A/B tests

An overall comparison is misleading: /lander-3 serves mobile only, so its 3.39% conversion is the lowest of all pages, but the cause is the device, not the page. A fair comparison within the gsearch nonbrand campaign, on desktop and in the same quarter, shows /lander-1 beating /home in Q3 2012 (4.73% vs 4.28%, bounce 47.9% vs 55.9%) and /lander-5 beating /lander-2 in Q3 2014 (10.34% vs 8.27%, bounce 34.8% vs 42.4%). After each test the business moved all traffic to the winning page, and the data confirms that was the right call.
**Decision:** keep /lander-5 as the desktop landing page. Every future A/B test must compare pages within the same channel, device and period.

## Question 5. Purchase funnel

The biggest drop on both devices is from the product page to the cart: only 46.0% (desktop) and 42.1% (mobile) of product page viewers add to cart. Mobile is worse than desktop at every step, with the largest gaps at Products → product page (68.2% vs 84.9%), cart → shipping (59.6% vs 70.1%) and shipping → billing (70.7% vs 83.0%). Overall, 100 desktop sessions produce 8.5 orders, while 100 mobile sessions produce only 3.1.
**Decision:** prioritise redesigning the product listing page and the checkout steps on mobile. The product page on both devices needs tests to raise the add-to-cart rate.

## Question 6. Primary products

Mr. Fuzzy accounts for 73.2% of revenue (1,419,768 USD) and 74% of orders, but has the lowest gross margin (62.0%). Sugar Panda (67.7%) and Mini Bear (67.9%) earn about 6 percentage points more margin but still hold a small share (9.3% and 1.0% of revenue). Mr. Fuzzy's margin rose slightly from 61.0% (2012) to 62.4% (2014), thanks to cross-sell items with a higher margin.
**Decision:** keep relying on Mr. Fuzzy for revenue, but give Sugar Panda more display space and advertising to lift the overall margin.

## Question 7. Refund rate

Mr. Fuzzy's refund rate usually sits at 3–7% per quarter, but two quarters break the 8% threshold: Q3 2012 (8.33%) and above all Q3 2014 (10.61%, 310 items refunded). The next quarter it fell back to 3.30%, which suggests a one-off incident with a specific cause (for example a faulty batch) that was then fixed. Sugar Panda also exceeded 8% in its first two quarters after launch (9.00% and 8.42%).
**Decision:** set a quarterly 8% refund alert per product. For new products, run stricter quality checks during their first 2 quarters.

## Question 8. Returning visitors

Returning visitors make up 16.6% of sessions but convert better (7.83% vs 6.64%) and bring 4.74 USD per session against 3.97 USD for new visitors. More importantly, 66.6% of returning visitors' sessions come from free channels (Organic 34.5%, Direct 32.1%), against only 7.9% for new visitors. Customers who already know the brand tend to find the website again without ads.
**Decision:** there is no need to pay for ads to bring back existing customers. Past buyers can be excluded from paid ad audiences to save budget.

## Question 9. Dependence on paid ads

The share of sessions from Paid Search fell from 99.1% (Q1 2012) to 76.8% (Q1 2015). Over the same period the two free channels grew from 0.9% to 23.2%. The trend is steady from quarter to quarter, disturbed only in the quarters with socialbook tests (10.9% in Q1 2014). Growing free traffic is a sign of a stronger brand.
**Decision:** track the share of free channels as a brand health indicator. As it grows, the budget for brand campaigns can be reduced gradually without losing much traffic.

## Question 10. Cross-selling

Cross-selling started at the end of September 2013. The cross-sell rate quickly reached about 35% of orders from Q2 2014 and stayed at 33.7–36.0%. As a result, the average order value (AOV) rose from 49.99 USD to a peak of 64.49 USD (Q3 2014). The most common pair is Mr. Fuzzy + Mini Bear (3,126 orders). Mini Bear sells mostly as a cross-sell: 4,437 cross-sell items against 581 sold as the primary product.
**Decision:** use Mini Bear as the default cross-sell suggestion for every primary product, instead of advertising it as a standalone product.
