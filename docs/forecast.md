# Four-week night demand | Decision and interview notes

[Interactive report](../reports/forecast/forecast.html) · [Forecast and intervals](../reports/forecast/outlook.csv) · [Scenarios](../reports/forecast/scenarios.csv) · [Cities](../reports/forecast/cities.csv)

**As of 22 November 2026, plan for 14,152 delivered night orders over 23 November–20 December.** The projected contribution is −₹3,32,683 with unchanged capacity and recent unit economics. The 95% demand interval reaches 15,719 at the high end, still below 20,900 orders needed to break even. Keep the expansion pause. Test coverage savings before depending on higher demand.

The forecast is anchored to the dataset's last full service week. It is a historical planning exercise. No observations after the cutoff were supplied to validate these four weeks. It estimates fulfilled orders under current conditions. It cannot measure searches, rejected orders or unmet demand.

## 1. Build a defensible time series

Use one delivered, non-test, deduplicated order by original IST placement. A refund is a financial adjustment, never another demand event. Include 00:00 through 03:59:59. Use 28 September–22 November 2026 only. Earlier dates were before availability. Treating them as zero demand would create artificial growth. The [SQL](../scripts/forecast.sql) constructs all service dates, joins observed deliveries and checks that all 56 days appear. A new missing night would require distinguishing a closure from missing data before release.

[Daily counts](../reports/forecast/daily.csv) roll up to [eight Monday–Sunday totals](../reports/forecast/history.csv) of 3,946, 3,766, 3,791, 3,560, 3,538, 3,637, 3,567 and 3,538. These sum to 29,343. Each week contains the same weekdays. Aggregating suits four-week planning and avoids fitting seven weekday parameters to eight repeats. It cannot schedule individual daily shifts. No annual seasonality, future promotional calendar, weather or holiday effects were inferred.

## 2. Compare simple models before choosing one

|Model|How it works|Balanced MAE|Pooled WAPE|Four-week forecast|
|---|---|---:|---:|---:|
|Last week|Repeat the most recent complete week|95.34|2.63%|14,152|
|Two-week mean|Average the last two complete weeks|113.46|2.97%|14,210|
|Simple exponential smoothing|Start at week 1, weight the new observation and previous level equally|141.22|3.66%|14,269|
|Expanding mean|Weight every observed week equally|200.39|5.39%|14,672|
|Linear trend|Fit a straight line to elapsed weeks and extrapolate, floored at zero|202.70|5.19%|13,433|

**Rationale.** A daily seven-day seasonal naive forecast repeats the last seven days. Summing its forecasts by complete week gives the same totals as last week. The short mean and smoothing trade responsiveness for stability. Fixing the smoothing weight at 0.5 avoids tuning on few observations. The expanding mean tests a stable long-run level. A trend tests continued decline. The launch period was elevated and recent values lie closer together. A complex seasonal model would have very few independent observations for its parameters.

**Backtest design.** Start with three complete weeks, enough to fit every candidate with multiple observations. At each Sunday cutoff from 18 October through 15 November, refit on the observed prefix. Predict up to four weeks with no future actuals supplied to that forecast. Advance by one week. This creates 5, 4, 3 and 2 verifiable predictions at horizons 1 through 4. Each model receives the same 14 targets. Repeated target dates and overlapping training sets make these errors dependent. The original history was inspected before choosing the candidates. This is exploratory model selection, without an untouched final holdout.

**Metrics.** Error equals forecast minus actual, so a positive value means overprediction. At each horizon take the mean absolute error, then average the four horizon means. This keeps short horizons from dominating. Last week scored (90.20 + 114.50 + 53.67 + 123.00) / 4 = 95.34 orders. Its pooled MAE was 94, RMSE 126.60 and bias +63.71. RMSE penalises large misses. WAPE divides the sum of absolute errors by the sum of matched actuals. It is not a guaranteed percentage error for the next month.

|Training through|Following four weeks|Predicted|Actual|Error|Absolute % error|
|---|---|---:|---:|---:|---:|
|18 Oct|19 Oct–15 Nov|15,164|14,302|+862|6.03%|
|25 Oct|26 Oct–22 Nov|14,240|14,280|−40|0.28%|

The trend won the first full window but undershot the second by about 1,030 orders. The two-week mean beat last week at lead two. Last week won the overall criterion with the lowest pooled RMSE as well. Two overlapping four-week windows share three weeks. Do not generalise the second window's small miss or treat the winner as proven superior. Compare the [scores](../reports/forecast/models.csv), [70 forecast rows](../reports/forecast/backtest.csv) and [full windows](../reports/forecast/full_windows.csv).

## 3. Explain the point forecast and intervals

|Week, IST|Orders|80% prediction interval|95% prediction interval|Base contribution|
|---|---:|---:|---:|---:|
|23–29 Nov|3,538|3,366–3,710|3,251–3,825|−₹83,171|
|30 Nov–6 Dec|3,538|3,295–3,781|3,133–3,943|−₹83,171|
|7–13 Dec|3,538|3,241–3,835|3,042–4,034|−₹83,171|
|14–20 Dec|3,538|3,195–3,881|2,965–4,111|−₹83,171|
|**Four weeks**|**14,152**|**13,214–15,090**|**12,585–15,719**|**−₹3,32,683**|

Round weekly figures only for display. The point forecast is 128 orders below the preceding 14,280 deliveries, about 0.90% lower. A flat expectation allows actual orders to vary. The model comparison range is different from a prediction interval.

**How the intervals work.** Assume weekly volume follows a random walk with no drift and independent, normally distributed changes with a common unknown variance. Use all seven observed changes. Their root mean square about zero is 120.96 orders. Under this assumption a future change divided by that estimated scale follows Student's t with seven degrees of freedom. No mean parameter is estimated. At lead h, the interval equals the last count plus or minus the appropriate t critical value times 120.96 times the square root of h. Use the unrounded scale and round endpoints out to whole orders.

A shock in the first future week affects all four levels. The four-week sum has innovation weights 4, 3, 2 and 1. Therefore its scale is 120.96 times √30. Adding the endpoints of four separate intervals would ignore their joint structure. These are pointwise weekly intervals and one interval for the sum. They do not guarantee simultaneous weekly coverage.

**What can go wrong?** [Coverage checks](../reports/forecast/coverage.csv) recompute the scale from the available prefix each time. Both bands covered 14 of 14 matched weekly values and 2 of 2 sums. Some training prefixes have only two changes. Launch volatility may make bands too wide for stable weeks, and a new demand shock could exceed them. The checks do not establish calibration. The intervals condition on the selected model and omit model-selection, pricing and capacity uncertainty.

## 4. Project contribution

Use the most recent four complete weeks for pricing and basket mix. This matches the planning horizon while reducing exposure to the initial promotional spike. Weight by deliveries, not by weekly averages. Pre-store contribution is 22% of discounted merchandise plus collected delivery fees less rider and packaging costs. The recent average is ₹49.3016768 per order, including ₹11.99 of fee income. This differs from ₹48.71 across all eight weeks. Only the projection uses the recent figure.

- Projected pre-store contribution = 14,152 × ₹49.3016768 = ₹6,97,717.33.
- Fixed expense = 16 stores × 28 nights × ₹2,300 = ₹10,30,400. This stays payable even if a store has no orders.
- Contribution = −₹3,32,682.67. The result excludes unlisted corporate overhead and daytime demand. Do not add the earlier experiment loss.
- Break-even = round ₹10,30,400 / ₹49.3016768 up to 20,900 deliveries. This requires 47.68% more orders, or 46.65 per store-night versus 31.59 forecast. At fixed volume the required margin before stores is ₹72.81 per delivery.
- Holding economics fixed, the 80% demand range maps to contribution of −₹3,78,928 to −₹2,86,438. The 95% range maps to −₹4,09,938 to −₹2,55,427. These ranges propagate volume uncertainty only. They are not comprehensive accounting risk intervals.

### Policy and cost stress tests

|Case|Four-week contribution|Interpretation|
|---|---:|---|
|Current mix|−₹3,32,683|Recent demand and economics persist|
|Volume +10%|−₹2,62,921|No extra capacity needed|
|Volume −10%|−₹4,02,445|Same fixed bill|
|₹5 lower rider cost|−₹2,61,923|₹70,760 saved at forecast volume|
|₹5 higher rider cost|−₹4,03,443|Symmetric exposure|
|Reverse 22% of refunds|−₹3,72,612|Deduct 22% of recent ₹12.82 refunded per order|
|Absorb all refunds|−₹5,14,179|Full recent refund rate in rupees per order|
|Paid fee across roster|−₹1,72,825|Illustrative policy change|

The baseline follows the cost sheet. Refund cases are alternatives. For the paid case, 6,850 recent control deliveries / 20,902 assigned controls × 42,000 customers gives 13,764 deliveries rounded. Use that arm's recent ₹62.31 pre-store contribution per order. The resulting improvement of about ₹1.60 lakh assumes the whole roster behaves like recent controls, no spillovers, similar customers and unchanged costs. It is a scenario from a different demand assumption, not a guaranteed saving or an exact rollout effect. Do not apply the historical lift again. A known pricing change would require a new forecast.

### Where to focus

|City|Allocated orders|Projected contribution|
|---|---:|---:|
|Bengaluru|4,801|−₹22,857|
|Mumbai|4,378|−₹41,163|
|Gurugram|2,544|−₹1,35,695|
|Hyderabad|2,429|−₹1,32,968|

Allocate network volume using the trailing four weeks' city shares. Floor fractional orders and give leftover units to the largest fractions. Use each city's trailing unit economics and four enabled stores. A common offset of less than ₹0.0001 per order reconciles rounding to the network forecast. These are budget allocations. They have no separate claim of city forecast accuracy. Investigate genuinely avoidable shifts in Gurugram and Hyderabad and measure service harm before booking savings.

## 5. Interview questions

**Why forecast dates that may already have passed?** The challenge asks for four weeks beyond available observations. A live forecast starting today would require updated order history. No real subsequent values were inferred.

**Why the same number every week?** Last week won on historical comparisons. It assumes the latest level is the best estimate until new evidence arrives. The widening ranges show uncertainty accumulating.

**Why avoid a random 80/20 split?** Training on later demand to predict earlier weeks leaks information. Walk-forward testing mirrors a sequence of decisions made with historical data only.

**Why choose balanced MAE?** The fourth week is part of the decision even though it has only two tests. Averaging by horizon gives it equal influence. The drawback is that those two errors are noisy. Show the pooled metrics alongside it.

**How would you answer someone quoting 97.37% accuracy?** WAPE of 2.63% is an aggregate backtest error over overlapping forecast comparisons. It does not assign a probability of correctness to a future order count.

**Why does the model not guarantee a loss?** The prediction band assumes unchanged operations and a particular process for volume. Margin, prices, fee mix and the store footprint can all change. A prediction interval is not a maximum possible value.

**How would you monitor this?** Each Monday, store the prior predictions, compare them with the completed week, log signed errors and coverage by lead, and rerun the candidate comparison. Investigate anomalies and structural changes before extending the model. The code deliberately pins v1.1 dates and checks. A production job must parameterize the cutoff, validate new coverage and refresh the report copy.

## 6. Reproduction

From the repository root after Phase 2, using the root requirements, run

```powershell
python scripts/forecast.py
python tests/test_forecast.py
python scripts/forecast_report.py
```

[Python implementation](../scripts/forecast.py) and [tests](../tests/test_forecast.py) accompany the [offline report generator](../scripts/forecast_report.py). The tests reconstruct weekly demand and margins from raw CSV, independently calculate model predictions, verify Student's t bounds and reconcile city and scenario totals. The calculator lets you vary volume and unit contribution separately. Its slider values are sensitivities. The HTML narrative is specific to this snapshot. No public dashboard changes were made.
