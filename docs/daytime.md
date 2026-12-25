# Phase 8 | Do night buyers change their daytime behaviour?

**Decision.** Keep the paid night fee and require evidence of incremental daytime gains before using them to justify longer hours. Night buyers are valuable customers. Their ₹23.63 lakh of combined contribution does not establish that opening at night created this value.

[Interactive report](../reports/daytime/daytime.html) · [Profiles](../reports/daytime/profiles.csv) · [Contrasts](../reports/daytime/comparisons.csv) · [Adjusted results](../reports/daytime/adjusted.csv) · [Weekly series](../reports/daytime/weekly.csv) · [Transitions](../reports/daytime/transitions.csv) · [City results](../reports/daytime/mix.csv)

## 1. Define the comparison before interpreting the numbers

Use every customer on the validated assignment roster. A night buyer has at least one delivered order placed from midnight up to 04:00 IST between 28 September and 22 November 2026 inclusive. Daytime covers 04:00 through the end of the day. Pre-launch covers 3 August through 27 September. Each period contains eight full weeks and the same weekday mix. No pre-launch deliveries were at night.

Use customer-level outcomes, including zeros, so someone who stopped shopping by day can affect the answer. The comparison group includes inactive customers. The separate day-only comparison specifically addresses people who still shop by day. A person can occur in both a broad cohort and its subsegment. Only sum mutually exclusive segments. Prior buyers are identified within the observed baseline, not lifetime history.

|Post-launch segment|Customers|Day deliveries|Night deliveries|Day CM per person|Night CM per person|Combined CM per person|
|---|---:|---:|---:|---:|---:|---:|
|Both periods of day|7,740|30,842|25,330|₹386.85|−₹69.72|₹317.14|
|Day only|28,612|113,541|0|₹385.71|₹0|₹385.71|
|Night only|1,228|0|4,013|₹0|−₹74.85|−₹74.85|
|No orders|4,420|0|0|₹0|₹0|₹0|

The 8,968 night buyers comprise 21.35% of the roster and account for 21.36% of post-launch day deliveries. Of 1,228 night-only customers, 743 previously bought by day and 485 had no observed pre-launch purchase. Calling all 1,228 converted day customers would overstate switching.

## 2. Spending and frequency

|Eight-week measure|Night buyers|No night orders|
|---|---:|---:|
|Customers|8,968|33,032|
|At least one day purchase|86.31%|86.62%|
|At least two day purchases|69.40%|69.42%|
|Day orders per person|3.439|3.437|
|Distinct daytime shopping dates per person|3.287|3.283|
|Median day orders|3|3|
|Day GMV per person|₹1,976.54|₹1,978.02|
|Median day GMV|₹1,526.72|₹1,527.86|
|Day GMV less refunds per person|₹1,939.81|₹1,942.47|
|Estimated day checkout per person|₹1,951.84|₹1,953.51|
|Day GMV per order|₹574.72|₹575.46|
|Combined orders per person|6.711|3.437|
|Combined GMV per person|₹3,530.98|₹1,978.02|

GMV measures merchandise value. The estimated checkout proxy subtracts recorded discounts and positive refund amounts, then adds delivery fees. It is not a payment ledger. Refunds follow the parent purchase. The group average order value divides total day GMV by total day deliveries. A customer with zero deliveries contributes to per-person means but has no personal basket size.

Unrounded differences give a day GMV gap of −₹1.48 (95% interval −₹44.08 to +₹41.12) and a frequency gap of +0.0018 orders (−0.0694 to +0.0731). Higher all-hours volume partly follows from defining night buyers by a purchase. A day-buyer-only comparison yields ₹2,290.14 versus ₹2,283.59 and 3.985 versus 3.968 orders. That comparison excludes everyone who stopped ordering by day.

## 3. Cannibalisation checks

Cannibalisation means a night order replaces a purchase that otherwise would have happened by day. The same customer cannot be observed simultaneously with and without night availability. No untreated launch region is supplied. These estimates are diagnostic.

|Per person|Night buyers before → after|Other customers before → after|Difference in changes and nominal 95% interval|
|---|---|---|---|
|Day orders|3.454 → 3.439|3.399 → 3.437|−0.053 [−0.114, +0.008]|
|Day GMV|₹1,991.08 → ₹1,976.54|₹1,960.87 → ₹1,978.02|−₹31.69 [−₹70.57, +₹7.20]|
|Day contribution|₹336.19 → ₹333.88|₹331.47 → ₹334.10|−₹4.93 [−₹11.90, +₹2.03]|

The order contrast equals (−0.01483) minus (+0.03818), giving −0.05301 orders per customer over eight weeks, p = 0.089. This is compatible with modest substitution as well as no change. It is not a percentage of night orders displaced. The groups selected their own behaviour and both had access. Future night buying may correlate with unobserved schedule changes, promotions or demand shocks.

**Why several checks?**

- **Baseline trend.** Splitting the pre-period into two four-week windows gives a difference in order changes of +0.006 (−0.037 to +0.049). One comparison cannot prove parallel trends.
- **Prior buyers.** Among customers with a prior purchase, 7,032 of 7,775 future night buyers returned by day (90.44%), versus 25,715 of 28,469 others (90.33%). Daytime lapse was 9.56% versus 9.67%. A lapse can occur without switching. The restricted change gap is −0.042 orders (−0.110 to +0.025).
- **Separate classification from outcomes.** Freeze groups after 25 October. Compare 7,496 early night customers against 34,504 others, including later adopters. In launch weeks 5–8 they placed 1.735 versus 1.709 day orders. Relative to the final four pre-launch weeks, the difference in changes is −0.0048 (−0.0514 to +0.0418). This avoids defining membership from the outcome window. Later adoption can dilute differences.
- **Adjust for observed characteristics.** A linear model compares groups at similar city, tenure, prior activity, prior orders, prior GMV and fee assignment. The adjusted gap is −0.033 orders (−0.089 to +0.022) and −₹21.64 day GMV (−₹55.56 to +₹12.27). Adjustment cannot remove unmeasured confounding. No post-launch spending or purchasing frequency enters the controls.
- **Use assignment for a different question.** Offering free delivery increased night orders by 0.0966 per assigned customer. Its daytime order difference was +0.0326 (−0.0260 to +0.0912), and day GMV difference was +₹27.40 (−₹7.69 to +₹62.48). No clear day displacement was detected from the waiver. The experiment changed fees, not access. The assignment limitations in [Phase 4](experiment.md) still apply.

### Statistical decisions

Compute each person's change first to keep observations from the same customer paired. Use a two-sided Welch comparison of those changes across groups. The standard error is the square root of the sum of each group's sample variance divided by its customer count. For the adjusted linear models use centered and scaled controls, one reference city and HC3 robust errors. These are exploratory pointwise 95% intervals with no multiplicity adjustment. Assume independent customers for inference. Shared store shocks can weaken this assumption. Calculated historical totals are exact for this snapshot. Uncertainty intervals describe model-based variability beyond those totals. A printed zero p-value can reflect floating-point underflow. No equivalence margin was specified, so a non-significant result cannot establish zero effect.

## 4. Profitability across the day

|Per customer over eight weeks|Night buyers|Others|Gap|
|---|---:|---:|---:|
|Day contribution|₹333.88|₹334.10|−₹0.22|
|Night contribution|−₹70.42|₹0|−₹70.42|
|Combined, cost sheet|₹263.46|₹334.10|−₹70.64|
|Combined, reverse 22% of refunds|₹246.08|₹326.28|−₹80.20|
|Combined, full refund expense|₹184.47|₹298.55|−₹114.08|

The post-launch night cohort generated ₹29,94,253.27 of day contribution and −₹6,31,513.43 by night, leaving ₹23,62,739.84. Of those customers, 7,019 (78.27%) contributed positively overall. The combined difference is −₹70.64 per person (−₹78.58 to −₹62.70), about 21.1% below others. Baseline adjustment yields −₹74.19. This is a difference in allocated profitability, not a causal loss from acquiring a night buyer. Unlisted overhead and lifetime value are unknown.

Only night buyers carry the night store expense in the accounting view. Before this expense their night orders contributed ₹14.29 lakh. The complete bill was ₹20.61 lakh. The fee-policy comparison holds that bill fixed, giving −₹7.47 incremental combined contribution per assigned customer. Do not add this experimental contrast to the accounting gap. Fixed cost can only be saved through actual changes in coverage or capacity.

|City|Night buyers, combined CM per customer|Other customers|Night CM per night buyer|
|---|---:|---:|---:|
|Bengaluru|₹327.97|₹327.00|−₹5.77|
|Mumbai|₹317.45|₹338.78|−₹30.86|
|Gurugram|₹151.76|₹338.19|−₹167.64|
|Hyderabad|₹154.39|₹335.72|−₹169.16|

Bengaluru's small positive combined gap does not imply profitable night service. Gurugram and Hyderabad remain priorities for testing operational changes. Compare randomized matched catchments with and without night coverage while holding prices constant. Monitor prior daytime demand, total contribution net of rerouting, unmet orders, service quality and spillovers. Size the test using area-level variance. Do not book the daytime cohort margin as incremental revenue.

## 5. Walkthrough questions

**Why is the no-night group larger than the day-only group?** It includes 4,420 inactive customers. Dropping them would select customers on post-launch purchases. Show the segment table to reconcile all 42,000 people.

**Why can the day order gap be positive while the change gap is negative?** Eventual night buyers started about 0.055 orders ahead. They finished only 0.002 ahead. The change in that gap is approximately −0.053.

**Did 743 customers switch?** They stopped ordering by day and ordered at night during this window. We cannot know which would have stopped anyway. The other prior buyers have a similar lapse rate.

**Is a night customer profitable?** On average, yes across both windows of the day, with ₹263.46 in contribution over eight weeks. The average night portion alone lost ₹70.42 per night customer. A positive combined total does not justify expanding service.

**Why are ₹21.52, ₹70.42 and ₹12.48 different?** The first is the loss per night delivery. The second allocates the entire night loss across the 8,968 buyers who placed those deliveries. The third measures the fee experiment's night effect per assigned person, including non-buyers, while capacity is fixed.

**What did AI get wrong?** An initial exploratory fee comparison used allocated total CM, producing −₹14.16 per assigned user. That mixes different shares of a common fixed bill into the fee effect. The corrected policy measure combines daytime CM with night variable CM. It reproduces Phase 4's −₹7.47. The allocated measure is retained for customer accounting only.

## 6. Reproduce

Run from the repository root after the Phase 2 and 4 scripts. Install root and dashboard requirements. The summary text is specific to v1.1. Regenerate and recheck narrative figures if data changes.

```powershell
python scripts/daytime.py
python tests/test_daytime.py
python scripts/daytime_report.py
```

[SQL](../scripts/daytime.sql) creates in-memory customer rows and groups. [Python](../scripts/daytime.py) exports aggregates and estimates uncertainty. [Validation](../tests/test_daytime.py) independently reconstructs membership, monetary totals and counts from CSV files using Python Decimal, checks weekly and segment totals, and reconciles the policy estimate. [Report generator](../scripts/daytime_report.py) embeds Plotly and aggregate values for offline viewing. The public dashboard is unchanged.
