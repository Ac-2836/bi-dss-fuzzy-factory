# APPENDIX A. WEEKLY REVENUE FORECAST (LINEAR REGRESSION AND SARIMA)

> Draft by B. Notebook: `5_DataMining/FuzzyFactory_Forecast.ipynb` (runs in about 4.5 minutes). This appendix complements Chapter 5: clustering shows **who** brings the revenue, the forecast shows how much revenue is **coming next**.

**Problem:** forecast weekly revenue to plan the ad budget and stock for the holiday season. The series has 155 full 7-day weeks (the first and last partial weeks are dropped). Training uses 127 weeks (up to 31/08/2014) and testing 28 weeks (01/09/2014 → 15/03/2015, holiday season included). Total revenue read from the warehouse matches the reconciliation figure of 1,938,509.75 USD.

![Revenue series](../images/PL_01_weekly_revenue.png)

*Figure A.1. Weekly revenue. Orange marks the 20/11–24/12 holiday season, dashed lines mark product launches.*

**The two models:**
- **Linear Regression:** features are a trend (week index), Fourier seasonality with a 52-week cycle, a holiday flag and a Valentine flag. The `holiday` coefficient is 3,736 USD: each holiday week brings about 3.7 thousand USD more than a normal week.
- **SARIMA** on log(revenue): the ADF test shows first differencing is needed. The configuration is chosen by AIC among 72 combinations, giving **SARIMA(0,1,1)(0,1,0)52**. The residuals have no autocorrelation left (Ljung-Box p = 0.65 / 0.73 / 0.74 at lags 4 / 8 / 12).

**Results on the 28 test weeks:**

| Model | MAE | RMSE | MAPE | Accuracy (1 − MAPE) |
|---|---|---|---|---|
| **SARIMA** | 5,053 | 6,705 | 16.96% | **83.04%** |
| Linear Regression | 7,569 | 8,825 | 24.94% | 75.06% |
| Naive (repeat last week) | 8,783 | 10,623 | 28.14% | 71.86% |
| Seasonal naive (same week last year) | 16,486 | 16,792 | 58.83% | 41.17% |

![Test forecast](../images/PL_05_test_forecast.png)

*Figure A.2. Actual values and the forecasts of the 2 models over the 28 test weeks.*

SARIMA wins on all 3 measures. Linear Regression assumes a linear trend, so it under-forecasts the 2014 holiday peak (its 28-week total is 26.7% below actual). SARIMA on the log scale models growth as a percentage and tracks the series more closely, though it is still about 11% too high in February–March 2015.

![12-week forecast](../images/PL_06_future_forecast.png)

*Figure A.3. Forecast for the next 12 weeks (16/03 → 01/06/2015) with a 95% confidence interval.*

The next 12 weeks are forecast at about 421 thousand USD in total, nearly double the same period in 2014 (221 thousand USD), in line with the business's growth rate. This can serve as the Q2 2015 revenue target, with the lower 95% bound as the cautious scenario.
