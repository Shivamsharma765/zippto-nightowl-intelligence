> Phase 11 update · [GitHub publication and live dashboard](../SUBMISSION.md) now include all bonuses. Older deployment notes are historical.

# Zippto Night Owl | AI walkthrough rehearsal

Use these answers as study notes. Explain the logic in your own words. Do not say you personally wrote code or performed reviews unless you did. The times below are a suggested rehearsal, not an official interview format.

## A five-minute route through the evidence

|Time|Show|Explain|
|---|---|---|
|0:00–0:40|[CFO memo](../reports/Zippto_CFO_memo.pdf)|29,343 night orders lost ₹6.32 lakh in contribution. Keep the fee and test coverage before expanding.|
|0:40–1:25|[Row flow](../reports/flow.csv)|Walk from raw events to a unique delivered order and its attached refund.|
|1:25–2:15|[Live dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html)|Switch Night to Day, restore Night and change refund policy. Explain why each number moves.|
|2:15–3:15|[Replay result](../reports/m7_evidence.txt)|Show that the order totals were right while 1,666 people were missing from the averages.|
|3:15–4:15|[Experiment](experiment.md)|Explain the 14.85% lift, fading response and ₹12.48 night contribution loss per assigned customer.|
|4:15–5:00|[AI disclosure](AI_USAGE.md)|Explain AI involvement, a limitation and the next decision that needs human judgement.|

**Opening practice.** “The question was whether the night service covers its costs. It earned ₹48.71 per delivery before the store bill. Each delivery had to carry ₹70.23 of that bill, leaving a ₹21.52 loss. The free-delivery test increased demand but reduced contribution. I would keep the fee, pause expansion and test whether fewer simultaneous shifts can preserve service in the two highest-loss markets.”

## AI use and verification

**1. What did the AI actually do?**  
Codex implemented the Python and SQL analysis, generated tests, interpreted findings, built and deployed the dashboard, and drafted the memo. The participant supplied the case, set the scope and directed successive phases. Distinguish that from any later personal review. The [disclosure](AI_USAGE.md) records the division of work.

**2. Show a real AI error that could have survived a superficial check.**  
The first lift was 14.32%. Order totals matched Q12, so a totals-only check would have passed. A left join preserved assigned customer rows but some outcomes were null. The average silently ignored them. Counting valid outcomes by arm exposed the mismatch. Run python tests/replay_denominator.py.

**3. Why exactly 1,666 missing customers if 33,032 had no night order?**  
The query joined all deliveries, including pre-launch ones. A daytime-only customer has a false night flag and hence zero night orders. A customer with no matched delivery has only a null flag. In this run 876 control and 790 treatment customers were missing from the means. Both kinds require zero.

**4. How do you know the fix worked?**  
The replay shows unchanged numerators of 13,589 and 15,754. The denominators increase from 20,026 and 20,308 to 20,902 and 21,098. The production SQL fills missing counts with zero. Python rejects masked fields and checks the rate difference against Q12. A separate raw CSV implementation initializes one record per assigned ID. See [test_experiment.py](../tests/test_experiment.py).

**5. Is verification independent when AI wrote both implementations?**  
Independent in implementation only. DuckDB groups rows and Python uses CSV records, dictionaries and decimal arithmetic. Different code paths expose some bugs. Shared interpretations can be wrong in both. The clearest example is responsibility for refunds, which requires a policy decision.

**6. What evidence is strongest, and what does Git prove?**  
The [isolated run](../reports/m7_evidence.txt) ties actual inputs, versions and source hashes to the outputs. Git shows the saved change sequence. It does not prove who typed the code, capture every failed draft or show that the participant personally reviewed it.

## Cleaning and SQL

**7. Reconcile all 340,249 records aloud.**  
Subtract 3,702 duplicate copies, 900 unique tests, 8,661 non-test cancellations and 10,005 refund events. The result is 316,981 deliveries over 16 weeks. A refund leaves the delivery population as a separate event and contributes its money adjustment through the parent order. The raw QA count of 917 includes 17 duplicates.

**8. Why would SELECT DISTINCT fail?**  
Only 1,133 copies agree on every original field. Another 2,569 differ in labels or representation. After normalizing placement time and city and removing source metadata from the comparison, the payload count equals the ID count. If substantive differences appear on new data, quarantine them before choosing a representative.

**9. Why trust store city and app time?**  
All 13 order labels map consistently to the four store cities. Matched rider and customer cities agree. All legacy timestamps have Z, and adding 330 minutes agrees with the named India time zone. Treating unzoned app times as IST is supported by matching duplicate pairs. No conversion should be applied twice.

**10. What happens at 04:00 or around launch?**  
Use local placement from 00:00 up to but excluding 04:00. A placement at 18:45 UTC on 27 September becomes 00:15 IST on 28 September and qualifies for launch. The rider schedule changes at 04:00. No eligible delivery lands exactly at the boundary.

**11. Why join refunds before filtering sales dates?**  
A refund occurs six hours later here. Event-time filtering would move 4,303 refunds between day and night, place 33 across launch, and risk losing 36 after the sales window. Aggregate positive refund amounts by parent, then left join to avoid losing unrefunded deliveries or multiplying them.

**12. How would you prove Q8 and Q9 use different denominators?**  
Q8 first groups night deliveries by customer. Of 8,968 night buyers, 7,687 ordered at least twice, or 85.72%. Q9 sums refunded rupees divided by gross rupees. Night refunds of ₹378,998.28 divided by ₹13,940,154.26 give 2.72%. Neither formula measures the probability that a newly assigned user converts.

**13. Why keep some null values?**  
Cancellations and refunds have no actual delivery duration. Filling them with zero would imply instant fulfillment if they entered a time calculation. Blank promotion codes agree with zero discounts. Missing counts after an assignment join are different because the outcome is the number of observed deliveries, for which no match means zero.

**14. Can you explain the filter in the Q12 join?**  
The left side must be all assignments. Apply the night condition in ON, then count matched order IDs. WHERE on the right-hand band would remove unmatched users. COUNT(*) would count their placeholder rows. The [answer table](../reports/answers.md) includes executable SQL.

## Money and operating decisions

**15. Why is GMV much larger than contribution?**  
Zippto retains 22% of discounted goods value plus the fee in the supplied model. Subtract rider, packaging and the store charge. Night revenue averages ₹113.71, less ₹58 and ₹7 leaves ₹48.71. Subtract ₹70.23 to get −₹21.52. Unlisted overhead prevents a company net-profit claim.

**16. Did you ignore refunds in the primary margin?**  
The primary calculation follows the stated revenue formula using gross delivered value less discounts. Refunds reduce net GMV in all cases. The policy does not say who bears them. Show the cost-sheet loss of ₹6.32 lakh, the 22% reversal loss of ₹7.15 lakh and full-loss case of ₹10.11 lakh separately. No scenario reverses fees without evidence.

**17. Explain the 275 flagged refunds.**  
They exceed discounted goods value but remain at or below gross GMV. This could reflect promotion settlement, which is undocumented. Preserve the amount and flag it. A cap would rewrite observed transactions. Ask Finance about promotion liability and refund funding.

**18. How did you verify the empty-store-night condition if none were empty?**  
The 16 enabled stores times 56 nights produce 896 calendar entries. A separate in-memory test removes one bucket of deliveries and reruns allocation. The ₹2,300 idle charge remains, and the full expense stays ₹2,060,800. An additional full calendar charge on top of allocated costs would double-count.

**19. Why not average the city margins?**  
Bengaluru has 10,070 deliveries while Hyderabad has 5,061. Sum contribution across cities and divide by total orders. Applying equal weights answers what an average city looks like. Our question concerns an average order.

**20. Is 47.22 a realistic break-even target?**  
It is ₹2,300 divided by unrounded contribution before store expense. Observed volume was 32.75 per store-night. The required 44.2% growth assumes unchanged unit economics. It is neither a forecast nor a promise that every site breaks even at that volume.

**21. Why are 141 profitable nights compatible with only one profitable store?**  
The first measure counts individual store-date pairs. The second sums eight weeks within each store. A profitable day can be outweighed by losses on other days. The sole positive store earned about ₹637 over eight weeks under the benchmark, a thin buffer.

**22. Which city would you address first?**  
Gurugram lost the most in total, ₹265,380. Hyderabad lost the most per order, ₹52.14. Together they accounted for about 84% of loss. Test shared coverage where catchments overlap. The dataset cannot establish actual route feasibility or cancellable staffing costs.

## Statistical challenges

**23. Did randomisation pass?**  
The 20,902 versus 21,098 split is compatible with a hypothetical 50/50 allocation, p = 0.339. City mix gives p = 0.492. The assignment algorithm is unknown. Previously active customers differed by 1.05 percentage points, with Holm-adjusted p about 0.0156. Report the imbalance even though its standardized size is small.

**24. Why use customer-level Welch inference for counts?**  
The estimand is the difference in mean orders per assigned customer. Each customer contributes one total, keeping repeat purchases together. Welch allows unequal group variances. The large groups support approximate inference and customer bootstrap intervals check sensitivity. Shared capacity and spillovers can still weaken the independence assumption.

**25. Explain absolute lift, relative lift and confidence without jargon.**  
The increase is 0.746706 minus 0.650129, about 0.09658 extra deliveries per person. Divide by the control mean to get 14.85%. The relative interval is 10.09% to 19.83%, calculated on the log ratio and transformed back. Under the assumptions, the interval procedure would cover the true effect in roughly 95% of repeated experiments.

**26. Does p = 1.66 × 10⁻¹⁰ mean the null is almost certainly false?**  
It measures how unusual a difference at least this extreme would be under equal group means and the test assumptions. It does not assign a probability to the null. It cannot resolve bad assignment or tell us whether the offer makes money.

**27. Did free delivery bring new customers?**  
The probability of at least one night order increased by about 0.35 percentage points with p = 0.377. Evidence for expanding the buyer base is inconclusive. Increased order frequency is consistent with the totals. Comparing only purchasers would condition on a post-assignment choice.

**28. How did you test novelty directly?**  
For each customer compute orders in weeks 3–8 divided by six minus orders in weeks 1–2 divided by two. Compare changes across arms. The treatment gap fell by about 0.01756 orders per person per week. A half-versus-half comparison and linear slopes also show fading. The split was exploratory. Other concurrent changes could explain the pattern.

**29. Why correct for multiple tests?**  
Eight weekly tests increase the chance of a chance finding. Holm ranks the p-values and applies increasingly less stringent cutoffs while controlling family-wise error. The weekly intervals remain pointwise. A final interval including zero does not prove a permanent zero effect.

**30. What do the bootstrap and regression each add?**  
Five thousand within-arm customer resamples gave a lift interval of 10.06% to 19.89%. The adjusted model uses pre-launch variables, city and treatment interactions with HC3 robust errors. Adjusted order effect +0.09699 and night contribution −₹12.49 are close to the raw estimates. Neither method guarantees random assignment.

**31. Why did more orders reduce contribution?**  
Per assigned customer, extra merchandise margin of ₹10.05 could not cover ₹16.25 of lost fees plus ₹6.28 of extra fulfillment. That is −₹12.48. A daytime gain of ₹5.01 brings the combined estimate to −₹7.47. The day-only result is sensitive to adjustment. The combined interval is ₹1.16 to ₹13.77 lower and is secondary.

**32. Why not add the ₹1.57 lakh experiment loss to the ₹6.32 lakh operating loss?**  
Actual night contribution already reflects the observed waiver policy. The experiment estimates a hypothetical paid-fee alternative for the treated customers and the combined figure includes day purchases. The shared fixed bill cancels only when capacity is held constant. These are different comparisons.

## Product, limitations and recovery

**33. Why does the experiment ignore the store widget?**  
Store selection identifies purchasers. The experiment needs everyone assigned. The operational view uses 352 base summaries plus hour and assignment aggregates and precomputed repeat counts while the experiment presents fixed aggregate results. The public client contains no customer-level rows. Aggregation is the safeguard. Compression alone offers no confidentiality.

**34. Is the dashboard on GitHub?**  
Phase 11 resolved the earlier 403 through authenticated Git. The public repository contains the history and dashboard/release.py. Vercel serves the [fast dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html) from dashboard/build.mjs. See the [current demo](final_walkthrough.md).

**35. What could reverse your recommendation?**  
Evidence that longer-run customer value exceeds the fee loss, a profitable targeted offer or genuinely avoidable coverage costs could justify another decision. Preserve a comparison group, check the full catchment and measure lost orders, service quality and contribution together. Four weeks is an initial trial proposal, not a powered experiment.

**36. What should you never claim?**  
Do not claim guaranteed marks, personal authorship of generated code, completed manual review without evidence, a verified randomisation algorithm, a proven cause of fading or realised savings from the proposed closures. State what is observed, what was calculated and what still needs testing.

## Closed-book rehearsal

Give yourself one minute for each task. Start with the conclusion, name the denominator, show a source and state one limitation.

- Reconcile the five stages of row counts without looking at the table.
- Explain why a left join can still omit people from a mean. Predict the replay totals before running it.
- Demonstrate a different refund policy and explain which components remain unchanged.
- Explain why higher order volume and lower contribution can coexist.
- Explain which recommendation would change if no shift costs could be avoided.

Use the [source and correction record](AI_USAGE.md) to check your answers. If asked about a step you have not performed yourself, say so and offer to demonstrate it.
