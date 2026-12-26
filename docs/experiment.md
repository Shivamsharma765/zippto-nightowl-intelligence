# Free night delivery increased orders but reduced contribution

**Decision** | Keep the INR 25 night fee as the default. Test a narrower waiver with a minimum basket or a capped initial offer before expanding. These alternatives have not been tested. Keep a concurrent holdout, define the intended allocation and primary economic outcome in advance, and measure repeat demand after the promotion.

For 28 September through 22 November 2026 IST, free delivery increased night orders per assigned customer by **14.85%**. The estimated night contribution effect was **-INR 12.48 per assigned customer**. Including daytime purchases brings the estimated effect to **-INR 7.47**. The latter is a secondary result with greater uncertainty. The experiment compares fee policies while stores are operating. It cannot establish the effect of closing them.

## 1. Who entered the calculation?

|Eight-week total|Control|Free delivery|
|---|---:|---:|
|Assigned on 28 September|20,902|21,098|
|No delivered night orders|16,476|16,556|
|At least one|4,426|4,542|
|Night deliveries|13,589|15,754|
|Night orders per assigned user|0.650129|0.746706|
|Observed fee per night delivery|INR 25|INR 0|

The assignment unit is the customer. Start with assignment, join customer data and left join cleaned deliveries. Keep a zero for every absent outcome. One customer's purchases are correlated. Treating 29,343 orders as independent would ignore that correlation and omit 33,032 people with zero night orders. Comparing only purchasers would condition on a choice made after treatment. The intention-to-treat (ITT) comparison keeps all 42,000 in their assigned groups even if they never used the offer.

The outcome is delivered orders placed from 00:00 inclusive to 04:00 exclusive local time. Refunded deliveries still count once. A refund belongs to the original purchase. The week starts Monday at midnight. The pre-period runs 3 August through 27 September. No night service existed then, so use total pre-launch purchasing for balance.

## 2. Randomisation audit

- Assignment and customer keys match one-to-one. All customers had signed up by launch. There were no mismatched order assignments. All observed night deliveries had the expected fees. These checks cannot confirm whether every non-buyer saw an offer.
- Assuming the intended allocation was 50/50, expected counts were 21,000 each. Pearson chi-square = 0.915 with 1 degree of freedom, p = 0.339. The observed split is compatible with equal allocation. The source does not specify the target ratio, random seed, assignment algorithm or blocking rules.
- A city-by-arm contingency test gave chi-square = 2.406 with 3 degrees of freedom, p = 0.492. No clear evidence of differing city mix.
- Check both size and statistical uncertainty of baseline differences. The standardized mean difference divides the arm gap by pooled within-arm standard deviation. The largest absolute value was 0.031. Small differences can be statistically detectable in large samples.

|Pre-launch measure|Control|Free|Raw p|Standardized difference|
|---|---:|---:|---:|---:|
|Signup age in days|256.57|253.62|0.00885|-0.0255|
|Any pre-period delivery|85.77%|86.82%|0.00173|0.0306|
|Orders|3.414|3.408|0.826|-0.0021|
|GMV, INR|1,972.91|1,961.78|0.534|-0.0061|
|Contribution, INR|333.57|331.40|0.484|-0.0068|

Pre-period activity remains imbalanced after Holm correction across nine individual baseline checks (adjusted p = 0.0156). Tenure does not (0.0708). This merits sensitivity analysis. Balance tests cannot prove random allocation. Causal interpretation depends on credible assignment, consistent logging and limited interference across customers sharing stores and riders. There are no logs of the randomisation process here.

## 3. Effect and uncertainty

Use the Q12 outcome as the primary demand metric. All differences below are free delivery minus control per assigned person over eight weeks. Two-sided tests use 5% significance. No prospective analysis plan was supplied. Treat other outcomes and time splits as exploratory. Report nominal 95% intervals unless indicated.

|Metric|Control|Free|Difference|95% CI for difference|p|
|---|---:|---:|---:|---:|---:|
|Night deliveries|0.65013|0.74671|+0.09658|0.06696 to 0.12619|1.66e-10|
|Any night delivery|21.18%|21.53%|+0.35 pp|-0.43 to 1.14 pp|0.377|
|Day deliveries|3.4213|3.4539|+0.0326|-0.0260 to 0.0912|0.275|
|Night contribution, INR|40.30|27.82|-12.48|-14.16 to -10.80|5.50e-48|
|Day contribution, INR|331.54|336.55|+5.01|-1.07 to 11.09|0.106|
|Combined contribution, INR|371.84|364.37|-7.47|-13.77 to -1.16|0.0204|

**Walkthrough arithmetic.** Divide 15,754 by 21,098 and 13,589 by 20,902. Subtract for the absolute effect. Divide that difference by the unrounded control rate for 14.85% relative lift (95% CI 10.09% to 19.83%). The larger order count coexists with inconclusive evidence of an increase in the share buying. This pattern is consistent with more repeat purchases. It does not identify which customers changed their behavior.

**Why Welch?** The null is equal arm means. Welch's test allows unequal variances and group sizes. Its standard error is the square root of the sum of the two sample variances divided by their respective arm sizes. Each arm has over 20,000 customers, supporting large-sample inference for means even with many zeros. We use Welch degrees of freedom for the absolute gap. For relative lift, form the interval on the log ratio of means using the delta method, then exponentiate and subtract one. The control mean is well above zero. A p-value measures how surprising a statistic at least this extreme would be under the null and model assumptions. It is not the probability that the null is true.

**Robustness.** Resample customers with replacement within each arm 5,000 times, retaining each customer's joint outcomes and time contrasts. Seed 20261222. Percentile intervals give 10.06% to 19.89% for relative lift, -14.18 to -10.79 INR for night contribution and -13.76 to -1.10 INR for total contribution. This checks sensitivity to distributional assumptions. It does not remove assignment bias.

**Baseline adjustment.** Regress outcomes on assignment, centered standardized tenure, prior activity, orders, GMV, contribution and three city indicators with treatment interactions. Centering makes the treatment coefficient the adjusted contrast at the pooled average mix. Separate slopes allow baseline relationships to differ. HC3 standard errors account for unequal residual variance and leverage. Adjusted order effect +0.09699 (0.06734 to 0.12664), night CM -12.49 (-14.17 to -10.81), total CM -7.13 (-12.31 to -1.96). The main conclusion holds. Day CM alone is sensitive to adjustment (+5.36, 0.45 to 10.26). Avoid promising a daytime benefit.

## 4. Did the lift fade?

|Launch week starting|Control orders|Free orders|Lift|Pointwise 95% CI|Holm p|
|---|---:|---:|---:|---:|---:|
|28 Sep|1,659|2,287|36.57%|26.97 to 46.91%|<0.001|
|5 Oct|1,649|2,117|27.19%|18.22 to 36.84%|<0.001|
|12 Oct|1,779|2,012|12.05%|4.14 to 20.55%|0.0093|
|19 Oct|1,652|1,908|14.42%|6.23 to 23.24%|0.0023|
|26 Oct|1,675|1,863|10.19%|2.23 to 18.77%|0.0337|
|2 Nov|1,703|1,934|12.51%|4.51 to 21.12%|0.0087|
|9 Nov|1,711|1,856|7.47%|-0.36 to 15.91%|0.124|
|16 Nov|1,761|1,777|-0.03%|-7.22 to 7.72%|0.994|

Weekly lift uses all assigned users every week. Holm adjustment limits the chance of one or more false positives across the eight weekly comparisons. Intervals are individual, not simultaneous. Week 8 still permits a modest effect in either direction.

**Direct test of fading.** After inspecting the weekly series, I used weeks 1-2 to represent initial trial and 3-8 for the rest. Early lift was 31.90% (24.50% to 39.73%). Later lift was 9.37% (4.62% to 14.34%). To compare unequal windows, calculate each customer's later orders divided by six minus early orders divided by two. Compare these customer changes across arms. This retains within-customer dependence.

The weekly gap shrank from 0.02524 to 0.00768 orders per assigned user. Change = -0.01756 (95% CI -0.02227 to -0.01284, p = 3.12e-13). A four-week versus four-week split gives -0.01192 (p = 5.47e-9). Comparing per-customer linear slopes gives -0.00337 orders per user per week of elapsed time (p = 5.48e-14). These checks support fading despite fluctuations. They cannot distinguish novelty from changes in promotions, demand or operations. A significant early result and an insignificant final week alone would not test the difference.

## 5. What did the offer cost?

|Night component per assigned user, INR|Control|Free|Impact on contribution|
|---|---:|---:|---:|
|22% of goods after discounts|66.30|76.36|+10.05|
|Fees collected|16.25|0.00|-16.25|
|Rider and packaging expense|42.26|48.54|-6.28|
|Contribution before shared fixed cost|40.30|27.82|-12.48|

The extra merchandise margin covers the additional fulfillment expense but leaves only INR 3.78 before the fee loss. Differences use unrounded inputs. Charging INR 25 on every treatment order as a counterfactual would assume all those orders happened at the paid price. The control arm estimates the fee revenue expected under that policy.

The same 896 store-nights cost INR 2,060,800 under either policy if capacity stays fixed. Allocating part of this bill to incremental orders would treat a shared fixed cost as avoidable. Phase 2 measures total service economics. This experiment measures the change from waiving fees. If rollout requires additional shifts or stores, include that extra cost separately. Combined CM is calculated within each customer before estimating uncertainty so day/night covariance is retained.

|Refund assumption|Night change, INR|Combined change, INR|
|---|---:|---:|
|Literal cost sheet|-12.48|-7.47|
|Reverse 22% of refunds|-12.73|-7.75|
|Absorb full refund|-13.64|-8.77|

Use the Phase 2 alternatives separately. Refund funding is unspecified. All three estimates are negative. Over the 21,098 treated customers the estimated incremental impact is **2,038 additional night deliveries**, **INR 263,248 less night contribution**, and **INR 157,497 less combined contribution** (combined 95% interval from INR 290,564 less to INR 24,431 less). Multiply the per-user difference by the treated population. These are estimated counterfactual differences, not ledger entries. Do not add this loss to Phase 2 or project it to a full rollout without capacity and spillover assumptions.

## 6. Reproduction and evidence

After the Phase 2 build, run python scripts/experiment.py then python tests/test_experiment.py at repository root. The [SQL](../scripts/experiment.sql) constructs one customer row with zero-filled counts. The [analysis](../scripts/experiment.py) uses NumPy and SciPy. The [independent tests](../tests/test_experiment.py) recompute from raw events. The [results directory](../reports/experiment/) includes assignment, arm totals, balance, effects, lift, weekly comparisons, bootstrap, adjustment and scaled impact. In effects.csv, buyer is a proportion, weekly values are per user and monetary values are INR. An exported p of zero reflects numerical underflow.

## Did free delivery increase basket size?

The ₹46.57 increase in night GMV per assigned user combines order frequency and basket size. AOV isolates the average order. Divide total night GMV by the number of night orders in each arm. The unrounded estimates differ by ₹0.99 (95% CI −₹4.21 to ₹6.19, p=0.708). Treating every order as independent would ignore repeat buyers. The delta method computes each assigned customer's residual GMV minus arm AOV times their orders, divided by mean orders per assignee. Sum the two arm variances of the mean and take the square root for the standard error. A separate covariance calculation checks it.

Conversion increased by 0.35 percentage points (95% CI −0.43 to +1.14, p=0.377). Both intervals include zero. The order lift is consistent with greater frequency, but the mix of buyers could change. The clearest commercial result is the ₹12.48 loss in incremental night contribution per assigned user. Page 8 of the report compares all five outcomes.
