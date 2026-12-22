# Can we trust the order records?

**316,981 distinct non-test deliveries** span all 112 dates from 3 August through 22 November 2026 IST. This is a proposed analysis population verified in memory. No source row was erased. Profitability remains open.

## Reconcile the rows first

Read this table top to bottom. Counts here are mutually exclusive. Other checks overlap.

|Decision in order|Rows separated|Rows remaining|
|---|---:|---:|
|Start with every event|0|340,249|
|Set aside extra copies by full event ID|3,702|336,547|
|Separate flagged QA events|900|335,647|
|Separate real cancellations|8,661|326,986|
|Keep refunds in a linked table|10,005|316,981|

[Flow by status and QA flag](../reports/flow.csv) explains why filtering first changes the duplicate count. Extra copies comprise 3,461 real deliveries, 101 real cancellations, 123 refunds and 17 QA rows. The raw QA count is 917. After deduplication there are 870 QA deliveries and 30 QA cancellations.

## What the files mean

|Source|Grain and role|
|---|---|
|README.md and questions.md|Version, scope, placed-time definitions and answer rules. The questions govern later analysis.|
|orders.csv|One event occurrence. The original order and its refund have different IDs. Keep IDs as text, monetary fields as exact decimals, flags as booleans and raw time as text until parsed.|
|customers.csv|42,000 unique customer IDs with city and signup date. No purchases before signup.|
|experiment_assignment.csv|One assignment per customer on 28 September. All keys match in both directions. Preserve all assigned customers, including zero purchasers, for later experiment work.|
|stores.csv|28 unique stores across four cities. Four of seven per city are night enabled. Use store_id for operating city and eligibility.|
|riders.csv|240 unique riders. Join on rider_id. City serves as a cross-check.|
|cost_rider_by_hour.csv|One rate per IST hour, 0 through 23. INR 58 at hours 0-3, 42 at 4-5 and 22-23, 34 at 6-21.|
|cost_sheet.json|Revenue rule is 0.22 times (GMV minus discount) plus delivery fee. Packaging is INR 7 per order. Each enabled store costs INR 2,300 per night since launch, including idle nights.|

Dimensions join many events to one key. Validate uniqueness before joining and use left joins to reveal unmatched rows. [Integrity results](../reports/integrity.csv) show no missing store, rider or hourly cost and no conflicting matched cities. All 917 missing customer links are QA. An inner join would hide these tests. The delivered population uses placed time. On time means delivered minutes at or below promised minutes.

## Proposed cleaning sequence and evidence

1. **Preserve source evidence.** Verify [file hashes](../reports/inventory.csv), retain original fields and calculate flags before filtering. The dataset README identifies expected mess. Additional patterns below are observations. The files do not establish which individual anomalies were deliberately planted.
2. **Normalize the clock.** All 102,224 raw legacy_pos times have a UTC Z suffix. The 238,025 app times are unzoned and treated as IST based on the two-source documentation and matching duplicate pairs. Add 5 hours 30 minutes exactly once to UTC. For example, 18:45 UTC becomes 00:15 the next day. Across raw events, 10,423 change date, 17,710 switch day/night and 201 cross launch compared with reading the clock literally. These are overlapping counts. Reject unknown formats for review. [Raw flags](../reports/flags.csv)
3. **Use store city after checking the mapping.** 102,359 raw labels differ from their store. All 13 labels map unambiguously to four cities. Trimming and lowercasing alone misses aliases such as Bombay, BLR, Bangalore, Gurgaon and Hyd. The [crosswalk](../reports/cities.csv) brackets labels so trailing spaces remain visible. Review any future label that maps to several cities.
4. **Compare copies before retaining one.** Every repeated ID occurs twice, so 7,404 rows participate. Whole-row DISTINCT leaves 339,116 rows, catching just 1,133 extras and missing 2,569. There are 1,547 IDs spanning both source systems. After replacing time and city with normalized values and ignoring source metadata, distinct payloads equal distinct IDs, 336,547. No substantive conflicts remain. Sort by source, city and timestamp to pick a consistent representative. Quarantine conflicting IDs if this equality fails on a new extract.
5. **Separate tests and cancellations.** is_test agrees with the combined T prefix, QA customer and INR 1 pattern. Prefer the flag to a price rule. All 171 raw discounts above GMV belong to QA (168 distinct IDs). No negative fees or negative discounts were found. [Amount exceptions](../reports/anomalies.csv)
6. **Respect meaningful blanks.** All 18,921 missing actual durations are explained by 8,793 cancellations and 10,128 refund rows. No delivered duration is missing. Filling blanks with zero would create false on-time records. All 280,899 blank promo codes coincide with zero discount. Preserve nulls. No other CSV fields are null.
7. **Link refunds after deduplication.** Every negative GMV row is REFUNDED and vice versa. Strip only the terminal -R from refund IDs. All 10,005 unique refunds match distinct real deliveries with the same customer, store and rider. All occur exactly six hours later. There are 66 full and 9,939 partial refunds against gross GMV. No amount exceeds gross GMV. [Refund checks](../reports/refund_checks.csv)
8. **Attribute by original placement.** Retain refund event time for audit. Using that time for sales would move 3,845 refunds across dates, 4,303 across bands and 33 across launch. There are 36 refund events beyond 22 November. Link before cutting the date range. For later net GMV, add signed refund GMV once to original GMV. Aggregate refunds by parent before a left join to prevent multiplying orders. Never charge a second delivery cost for a refund.
9. **Flag an unresolved financial definition.** [275 refunds](../reports/timing.csv) exceed GMV less discount. The records do not explain discount reversals or the refund basis for margin. Preserve the signed amounts without capping. Confirm how refunds affect margin before interpreting profitability. The stated revenue formula alone does not resolve this.
10. **Check the calendar.** Use midnight inclusive to 04:00 exclusive IST, consistent with the rider cost change at 04:00. No eligible delivery is exactly at 04:00. Launch includes 28 September at midnight. No eligible night deliveries precede launch or use disabled stores. The full 16-store by 56-night grid has [896 combinations and zero empty nights](../reports/coverage.csv). Keep that grid even if a future extract has gaps. [Delivery checks](../reports/exceptions.csv)

## Walkthrough in plain language

A row can be a copy, a test, a cancellation or a refund. I first check which records describe the same event, then separate events according to their business meaning. I count a refunded delivery once and attach its money adjustment to the original purchase. I can explain every difference between the raw count and the delivery count, and I can rerun those checks from the untouched ZIP.
