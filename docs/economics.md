# Phase 2 | Why night delivery loses money

From 28 September through 22 November 2026 IST, 29,343 night deliveries generated INR 1,429,286.57 after riders and packaging. Keeping 16 stores open for 56 nights cost INR 2,060,800. The resulting contribution was **negative INR 631,513.43**. All four cities lost money on average. The sign holds under every refund convention tested.

## Rebuild and inspect

Run python scripts/build.py from the repository root after following the README setup. It reruns the audit and six snapshot tests, builds provisional files, reopens them for five further tests and replaces the local outputs only after validation. Optional ZIP input works as in Phase 1. Run python tests/test_economics.py to check published outputs. Run [walkthrough.sql](../scripts/walkthrough.sql) in DuckDB for the example, refund breakdown and break-even calculation.

|Local file in data/processed|Grain and use|
|---|---|
|clean.parquet|316,981 delivered orders over 16 weeks. Includes customer signup and assignment, placement time, canonical city, on-time flag, original amounts and linked refunds.|
|refunds.parquet|10,005 refund events. Includes the original order ID, signed GMV, positive refund amount and both timestamps.|
|economics.parquet|The same 316,981 orders with revenue, costs and three margin measures. Filter since_launch for these results.|
|nights.parquet|896 enabled store-date pairs with volume, fixed cost and idle cost. Use this as the cost control.|

Do not append these tables to each other. For future assignment-based analysis, start from all assignments. A customer's assignment on a pre-launch purchase is descriptive metadata only.

## From raw events to one delivery

1. [Audit rules](../scripts/checks.sql) preserve the original inputs. Verify hashes and normalized duplicate equality. Convert Z times to IST once, keep app times local, and use the checked store city. A UTC evening can become a local night. Night is 00:00 inclusive through 04:00 exclusive. Launch begins at local midnight on 28 September.
2. Rank copies by source, spelling and raw time. The audit verifies equivalent normalized payloads, so retaining rank one is reproducible for business fields. From 340,249 rows separate 3,702 extra copies, 900 unique tests, 8,661 real cancellations and 10,005 refunds. The private audit ledger retains all dispositions.
3. Keep a refunded delivery in the count because it was fulfilled. Remove only the terminal -R for matching. Check parent, customer, store, rider and amount. Aggregate refunds before the left join so a sale appears once. Zero means no linked refund. Preserve missing promo codes. Compare delivered minutes <= promised minutes.
4. Join refunds before the launch filter. A refund six hours later could change time band or land after the observation window. For sales analysis, use the original placement. The 33 refunds crossing launch stay with pre-launch purchases. The 36 beyond the final day still count against their original orders.

## What to say about refunds

**Net GMV is defined. Refund liability is unspecified.** Keep signed_gmv negative in the event table and refund_amount positive in the delivery table. Net GMV equals original GMV less refund_amount. Discounts enter revenue separately. Subtracting a negative number would increase sales.

The cost sheet explicitly defines revenue as 22% of (GMV minus discount) plus delivery fee. The questions distinguish GMV from net GMV. My primary interpretation uses delivered GMV in that literal formula and reports refunds separately. This is a benchmark for the specified calculation. It does not establish who bears the refund. Show the other two cases alongside it.

|Convention|Calculation per order|Day INR|Night INR|Night total INR|
|---|---|---:|---:|---:|
|Cost sheet, cm_sheet|Revenue less rider, packaging and allocated store cost|97.17|-21.52|-631,513.43|
|Goods margin reversal, cm_reversed|cm_sheet less 22% of refund|94.88|-24.36|-714,893.05|
|Full platform loss, cm_full_loss|cm_sheet less 100% of refund|86.76|-34.44|-1,010,511.71|

The reversal case uses net GMV inside the 22% formula. The full-loss case assumes Zippto funds each rupee without recovery. These are alternative scenarios. Never apply both adjustments. Retain the original fee and discount because all refund records have zero fee and discount. Charge rider and packaging once. A second fulfillment is absent.

Since launch there were 1,357 night refunds worth INR 378,998.28 and 4,320 day refunds worth INR 1,503,782.75. Across all weeks, 275 refunds exceed discounted merchandise value but none exceeds gross GMV. Of these, 30 night and 144 day cases are post-launch. Keep them flagged without capping. The reversal scenario can produce negative goods revenue. Ask finance who funds refunds, whether promotions reverse and whether fees are returned before claiming realized profit.

## Cost allocation and interpretation

Use the IST placement hour for rider cost. Night is INR 58. Day varies between INR 34 and 42. Packaging is INR 7 per delivery. The only specified fixed expense is the incremental night store cost. No daytime rent or other overhead is inferred. Contribution is not company net income.

Build the full calendar first. Divide INR 2,300 by actual night deliveries at each enabled store on each date. Allocate integer units of INR 0.0001, assigning any remainder in order-ID order. This conserves the total to four decimal places. For empty nights, carry INR 2,300 into the city and network expense without creating a dummy delivery. Never add the full grid again after allocation. Only idle_cost is outstanding. No actual nights were empty. A simulated empty night retained the full expense.

|Per delivery, INR|Day|Night|
|---|---:|---:|
|Delivered orders|144,383|29,343|
|GMV|575.30|475.08|
|Discount|11.73|10.84|
|Delivery fee|15.00|11.58|
|Revenue|138.99|113.71|
|Rider|34.81|58.00|
|Packaging|7.00|7.00|
|Contribution before store cost|97.17|48.71|
|Store cost|0.00|70.23|
|Contribution after store cost|97.17|-21.52|

Divide aggregate contribution by delivered order count. Averaging city averages would overweight smaller markets. Round only for display. [Totals](../reports/summary.csv) and [per-order breakdown](../reports/unit_bridge.csv) include network and city rows. Filter market to All or individual cities to avoid double counting.

|City|Night orders|Store cost per order|CM per order|Total CM, INR|
|---|---:|---:|---:|---:|
|Bengaluru|10,070|51.16|-1.77|-17,815.72|
|Mumbai|8,973|57.42|-9.41|-84,421.58|
|Gurugram|5,239|98.34|-50.65|-265,379.95|
|Hyderabad|5,061|101.80|-52.14|-263,896.17|

Each city incurred INR 515,200. Hyderabad lost the most per delivery. Gurugram lost the most in total. Of 896 store-nights, 141 had positive cost-sheet contribution. At unchanged mix and capacity, INR 2,300 divided by unrounded contribution before stores implies 47.22 orders per store-night to break even versus 32.75 observed, or 44.2% more volume. A single store at the average economics would need 48 whole orders. This is a threshold, not a demand forecast. A positive average before store cost also means an extra order can help an already-open store. Closing a store is a separate decision about avoidable costs and displaced demand.
