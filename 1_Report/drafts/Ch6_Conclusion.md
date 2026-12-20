# CHAPTER 6. CONCLUSION

> Draft by B. Budget about 3 pages (including references).

## 6.1. Results

- **Data warehouse:** the `FuzzyFactoryDW` warehouse follows a snowflake schema with 1 fact table, `Fact_Session` (472,871 rows), and 9 dimension tables. Data is prepared in Python and loaded with SSIS (Multicast, Sort). All 22 reconciliation checks match the source data.
- **OLAP cube:** the `FuzzyFactory` cube on SSAS Multidimensional has 6 dimensions, 19 measures and 18 calculated members. Every ratio is computed as total/total.
- **Analysis:** 10 management questions are answered with 3 tools on the same cube (MDX, Excel PivotTables, Power BI). All 3 tools return the same numbers, which match 10/10 the reference answers computed independently in Python.
- **Data mining:** sessions are clustered with K-Means and Agglomerative, giving 4 visitor groups. The 2 algorithms agree (ARI 0.754). A weekly revenue forecast with SARIMA reaches 83% accuracy (Appendix A).

## 6.2. Key findings for decision makers

1. The business grows fast: 2014 revenue is 2.74 times 2013, and the conversion rate rose from 4.14% to 8.44%. Revenue always peaks in November–December.
2. Paid ads still bring 80% of traffic, but the share of free channels grew from 0.9% to 23.2%. Returning visitors mostly come back through free channels.
3. Mobile converts about 3 times worse than desktop and loses visitors at every funnel step. This is the biggest area for improvement.
4. 63% of sessions are new visitors from ads who leave immediately without buying. The 15% of sessions that go deep into the funnel bring 87.5% of revenue.
5. Cross-selling lifted the average order value from 49.99 to about 64 USD. Mini Bear is the main cross-sell product.

## 6.3. Limitations

- The data covers only 3 years, and 2015 has only 2.5 months. There is no ad cost data, so channel ROI cannot be computed.
- The cube uses a single session-level fact table, so item-level analysis has to go through the Order Mix dimension.
- Agglomerative only runs on a sample. Most clustering features are 0/1, so cluster separation is moderate.
- The Power BI file uses a Live connection to the cube, so opening it requires rebuilding the warehouse and the cube by following the instructions in the repository.

## 6.4. Future work

- Add ad cost data to compute cost per acquisition (CPA) and ROI by campaign.
- Use incremental loads instead of full reloads, and schedule the SSIS package to run automatically.
- Assign a K-Means cluster to each new session on arrival to personalise landing pages and bids.
- Refresh the forecasting model weekly and feed the forecast into Power BI.

## References

1. Maven Analytics. *Maven Fuzzy Factory (Toy Store E-Commerce Database)*. Maven Analytics Data Playground.
2. Microsoft. *SQL Server Integration Services documentation*. Microsoft Learn.
3. Microsoft. *Analysis Services Multidimensional and MDX reference*. Microsoft Learn.
4. Microsoft. *Power BI: Connect to SSAS multidimensional models*. Microsoft Learn.
5. Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
6. Seabold, S. & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. *Proceedings of the 9th Python in Science Conference*.
7. Kimball, R. & Ross, M. (2013). *The Data Warehouse Toolkit* (3rd ed.). Wiley.
