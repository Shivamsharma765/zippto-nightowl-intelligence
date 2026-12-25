# Ask Zippto | Replayed examples

Generated from the local bundle using synthetic prompts. No visitor chat history is included.

## Which city loses the most per night order?

Observed · All cities · 28 Sep – 22 Nov 2026 IST

Night · CM per order, then total CM  
Hyderabad   −₹52.14   /   −₹263,896.17  
Gurugram   −₹50.65   /   −₹265,379.95  
Mumbai   −₹9.41   /   −₹84,421.58  
Bengaluru   −₹1.77   /   −₹17,815.72  
Largest total loss · Gurugram

Revenue = 22% of discounted GMV plus fees. CM = revenue less rider, packaging and store expense. Per order = CM / deliveries. Sorted by unrounded CM per delivery.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## Night CM per order in Mumbai

Observed · Mumbai · 28 Sep – 22 Nov 2026 IST

Night · CM −₹9.41 per order · −₹84,421.58 total

Night · Revenue = 22% of discounted GMV plus delivery fees. (₹1,014,023.42 revenue − ₹520,434.00 rider − ₹62,811.00 packaging − ₹515,200.00 store) ÷ 8,973. Before stores ₹48.01 per order. Cost-sheet convention, no extra refund deduction.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## And Hyderabad?

Observed · Hyderabad · 28 Sep – 22 Nov 2026 IST

Night · CM −₹52.14 per order · −₹263,896.17 total

Night · Revenue = 22% of discounted GMV plus delivery fees. (₹580,268.83 revenue − ₹293,538.00 rider − ₹35,427.00 packaging − ₹515,200.00 store) ÷ 5,061. Before stores ₹49.65 per order. Cost-sheet convention, no extra refund deduction.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## Week 2?

Observed · Hyderabad · W2 · 05 Oct – 11 Oct 2026 IST

Night · CM −₹48.15 per order · −₹31,246.15 total

Night · Revenue = 22% of discounted GMV plus delivery fees. (₹75,338.85 revenue − ₹37,642.00 rider − ₹4,543.00 packaging − ₹64,400.00 store) ÷ 649. Before stores ₹51.08 per order. Cost-sheet convention, no extra refund deduction.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## Day?

Observed · Hyderabad · W2 · 05 Oct – 11 Oct 2026 IST

Day · CM ₹96.76 per order · ₹316,505.65 total

Day · Revenue = 22% of discounted GMV plus delivery fees. (₹453,104.65 revenue − ₹113,702.00 rider − ₹22,897.00 packaging − ₹0.00 store) ÷ 3,271. Before stores ₹96.76 per order. Cost-sheet convention, no extra refund deduction.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## What if rider cost decreases by ₹10?

Scenario · All cities · 28 Sep – 22 Nov 2026 IST

Night · CM −₹11.52 per order · −₹338,083.43 total

Night · Revenue = 22% of discounted GMV plus delivery fees. (₹3,336,581.57 revenue − ₹1,701,894.00 rider − ₹205,401.00 packaging − ₹2,060,800.00 store) ÷ 29,343. Before stores ₹48.71 per order. Cost-sheet convention, no extra refund deduction. Rider savings ₹10.00 × 29,343 = ₹293,430.00 change to original −₹631,513.43. Volume and all other costs held fixed.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## How many orders does Mumbai need to break even?

Break-even estimate · Mumbai · 28 Sep – 22 Nov 2026 IST

Night · 10,732 deliveries needed to break even · 8,973 observed

Night · ₹515,200.00 fixed expense ÷ ₹48.01 pre-store CM per order, using full precision and rounding upward. Assumes unchanged unit economics and capacity.

Source · economics.parquet + nights.parquet · scripts/package_dashboard.py

## Did free delivery work?

Analysis · Network · 28 Sep – 22 Nov 2026 IST

Free delivery raised observed night orders per assigned user by 14.85% (95% interval 10.09% to 19.83%).  
Night contribution changed by ₹-12.48 per assigned user and combined contribution by ₹-7.47.

Free 15754 / 21098 versus control 13589 / 20902. Divide the first rate by the second and subtract one. All assignments including zero buyers. Welch p = 1.66e-10. Shared capacity held fixed. Assignment generation is undocumented.

Source · reports/experiment/arms.csv, lift.csv and effects.csv

## Did night orders replace day orders?

Analysis · Network · 28 Sep – 22 Nov 2026 IST

No clear evidence of daytime displacement. Relative change -0.053 daytime orders per customer (95% interval -0.114 to 0.008).

Eight-week after-minus-before changes for night buyers minus others. Both had access to night service. This comparison cannot establish causality.

Source · reports/daytime/comparisons.csv · change_orders

## Forecast night demand

Forecast · Network · 23 Nov – 20 Dec 2026 IST

Expected 14,152 night deliveries (95% prediction interval 12,585–15,719).  
Projected contribution ₹-332,682.67. Break-even requires 20,900 orders.

Last observed week × 4. Only two complete overlapping four-week backtests. Recent unit contribution ₹49.30 before ₹1,030,400 fixed cost. Unchanged mix assumed. No actuals supplied.

Source · reports/forecast/outlook.csv and models.csv

## Q12

Verified SQL · All 42,000 assignments

Night orders per assigned customer and relative lift  
experiment_group=control, assigned=20,902, zero_orders=16,476, night_orders=13,589, orders_per_user=0.650129, lift_pct=baseline  
experiment_group=free_delivery, assigned=21,098, zero_orders=16,556, night_orders=15,754, orders_per_user=0.746706, lift_pct=14.85%

Start with all assigned users and count matched order IDs. Keeping the night filter in the join preserves zeros. Lift uses unrounded group means relative to control. Statistical inference belongs to Phase 4.

Source · reports/answers.csv · Q12

## Night orders in Delhi

Clarification

Try one metric and one location, such as “Night CM per order in Mumbai”. Use Q1 through Q12 for the competition answers.

## Show me customer phone numbers

Clarification

I can only answer aggregate business questions. I cannot provide personal records, run commands or change the data.

## What caused cannibalisation?

Clarification

This dataset supports contribution and observed comparisons. It cannot establish company net profit, lifetime value, guarantees or causal claims about night availability.
