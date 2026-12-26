# CFO walkthrough | Defending the recommendation

[One-page decision memo](../reports/Zippto_CFO_memo.pdf) · [Interactive evidence](https://zippto-nightowl-intelligence.vercel.app/explore.html)

## Opening statement

“We delivered 29,343 night orders in eight weeks. Each contributed ₹48.71 before the cost of opening stores. That paid for about 69% of the night store bill. I recommend keeping the ₹25 fee, freezing new night capacity and testing fewer simultaneous shifts in the two cities that generated 84% of the loss. I would book no savings until Finance verifies which costs actually disappear.”

## Why pause expansion without closing every store?

Over 56 nights, 16 enabled stores incurred 896 charges of ₹2,300, or ₹20,60,800. Merchandise margin and delivery fees less riders and packaging contributed ₹14,29,286.57. Subtract the store bill to get −₹6,31,513.43. Divide by 29,343 before rounding. Positive contribution before store cost means an extra order can help an already-open store. Opening another store adds a fresh fixed charge. Daytime contribution excludes unspecified overhead, so ₹97.17 is not net profit.

Do not confuse two time scales. 141 of 896 individual store-nights were positive. Only one of 16 stores was positive when summed over all eight weeks, by just ₹636.62. Both statements use the literal cost-sheet benchmark. A profitable Friday can coexist with an unprofitable month.

## Why treat the cities differently?

Each city has four night stores, 224 store-nights and ₹5,15,200 of fixed expense. Current volume is deliveries divided by 224. Break-even volume is ₹2,300 divided by that city's contribution per order before store costs. Required growth is fixed cost divided by total pre-store contribution minus one. Hold prices, fee mix, fulfilment rates and capacity constant. These thresholds are scenarios. Recompute them after changing fees.

|City|Observed orders per store-night|Break-even|Volume growth needed|Reason for the proposed test|
|---|---:|---:|---:|---|
|Bengaluru|44.96|46.57|3.6%|Close to break-even. Test opt-in reminders with a holdout at the paid fee. Check additional contribution after messaging costs. Avoid subsidising existing demand.|
|Mumbai|40.06|47.91|19.6%|Test relevant basket add-ons without extra discount. At 22% margin, a ₹9.41 gap needs about ₹42.77 more discounted merchandise per order if costs and conversion hold. Compare contribution per eligible customer to capture lost conversions.|
|Gurugram|23.39|48.23|106.2%|Largest absolute loss at ₹2,65,380. Test sending nearby orders to a neighbouring store only when the original shift can be removed. Longer routes could consume the saving.|
|Hyderabad|22.59|46.32|105.0%|Worst loss per delivery at ₹52.14. Where coverage overlaps, alternate which stores open and check capacity, late deliveries and lost demand across the full area.|

Gurugram plus Hyderabad lost ₹5,29,276.13. Dividing by the network loss gives 83.81%. This identifies where to investigate. It does not imply those losses are recoverable. The files lack route distances, shift contracts, local capacity and actual coverage overlap. These interventions are proposals, not tested findings.

## Why retain the ₹25 fee?

Compare the same eight weeks for all 42,000 assigned customers, including 33,032 who never purchased at night. Per assigned user, extra merchandise margin of ₹10.05 less ₹16.25 of foregone fees and ₹6.28 of extra fulfilment leaves −₹12.48. The 95% interval is −₹14.16 to −₹10.80. Daytime contribution increased an estimated ₹5.01, but the unadjusted interval includes zero. Combining both outcomes within each customer gives −₹7.47 (95% interval −₹13.77 to −₹1.16). The combined result is secondary. Baseline activity differed slightly, and adjustment still gives −₹7.13.

The 14.85% order lift was real in the observed comparison, yet the gain weakened. Weeks 1–2 showed 31.90% lift versus 9.37% later. The within-user change test supports a decline. The split was exploratory and does not identify novelty as the sole cause. The assignment mechanism is undocumented. Avoid assuming the first fortnight will persist.

**Avoid double counting.** The ₹6.32 lakh operating loss already includes actual fee waivers. The ₹1.57 lakh combined incremental loss is the estimated difference for 21,098 treated users versus a paid-fee counterfactual, including day orders. Never add these amounts. A fee change leaves store shifts unchanged under the experiment assumptions. A coverage change may remove some shifts. That is why the two decisions use different cost calculations.

## What should Finance approve?

1. Verify the avoidable part of each ₹2,300 shift, staffing commitments and feasible catchments before changing coverage. Where costs are locked in, postpone reductions until contracts can change.
2. Use four weeks as an initial operational trial to observe four repetitions of each weekday. This is a proposed duration, not a power calculation. Use historical variation to size the trial and extend if inconclusive. Compare matched areas with unchanged service, alternate coverage by weekday where feasible and keep fees identical in both arms. Measure neighbouring stores together to capture displaced orders.
3. Estimate the change in area contribution before fixed costs plus verified avoided fixed costs less new costs not already captured. Track daytime displacement, refunds, on-time delivery, and unmet demand. Add attempted-order or availability logging because completed orders miss abandoned purchases. Agree on service limits before testing. Stop if service worsens and expand only with credible positive net savings.
4. Confirm who funds refunds. The cost sheet gives 22% of discounted merchandise plus fees. Deducting 22% of refunds changes the loss to ₹7.15 lakh. Full liability gives ₹10.11 lakh. These are alternative treatments, never cumulative. The expansion recommendation holds across all three.

## Evidence and reproduction

See [financial totals](../reports/summary.csv), [experiment effects](../reports/experiment/effects.csv), [scaled effects](../reports/experiment/scaled.csv) and [analysis](experiment.md). Run python scripts/cfo.py after Phases 2 and 4 with DuckDB, ReportLab 5.2.0, pypdf 7.4.2 and Windows Segoe UI. The script checks the current snapshot and one-page output. Narrative and rounded figures are specific to v1.1. Recheck them before reuse with new data.
