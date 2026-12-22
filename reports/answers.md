# Zippto Night Owl | 12 verified business answers

All amounts are INR. Night covers 00:00 inclusive to 04:00 exclusive IST. Q02 through Q09 and Q12 use placements from 28 September through 22 November 2026. Q01 covers all 16 weeks. Q10 and Q11 use raw events.

Run the shared setup once in DuckDB from the project root. Each section pairs the result with its executed SQL. The [CSV](answers.csv) includes the setup in each query that requires it.

## Shared setup

```sql
-- Run from the project root in DuckDB after scripts/build.py.
CREATE OR REPLACE TEMP VIEW sales AS
SELECT * FROM 'data/processed/economics.parquet' WHERE since_launch;

-- Rebuild contribution from pre-store amounts and the complete calendar.
CREATE OR REPLACE TEMP VIEW city_cm AS
WITH volume AS (
  SELECT city, band, count(*) AS n, sum(variable_cm) AS before_store
  FROM sales GROUP BY city, band
), costs AS (
  SELECT city, 'Night' AS band, sum(fixed_cost) AS expense
  FROM 'data/processed/nights.parquet' GROUP BY city
)
SELECT city, band, coalesce(n,0) AS n,
       coalesce(before_store,0) - coalesce(expense,0) AS cm
FROM volume FULL JOIN costs USING (city, band);
```

## Q01 | Cleaned deliveries across 16 weeks

| deliveries |
| --- |
| 316,981 |

Count one row per delivered order, including refunded deliveries. Use the full 16 weeks.

```sql
SELECT count(*) AS deliveries FROM 'data/processed/clean.parquet';
```

## Q02 | Net GMV by city since launch, INR

| position | city | net_gmv |
| --- | --- | --- |
| 1 | Bengaluru | 32,123,771.74 |
| 2 | Mumbai | 29,164,027.49 |
| 3 | Gurugram | 17,017,372.66 |
| 4 | Hyderabad | 16,815,852.52 |

Subtract positive refund amounts from original GMV. Rank by the resulting city totals. Attribute refunds to placement time.

```sql
SELECT rank() OVER (ORDER BY sum(gmv-refund_amount) DESC) AS position,
       city, sum(gmv-refund_amount) AS net_gmv
FROM sales GROUP BY city ORDER BY position, city;
```

## Q03 | Night share of deliveries

| night_orders | deliveries | night_pct |
| --- | --- | --- |
| 29,343 | 173,726 | 16.89% |

Divide night deliveries by all deliveries since launch, including both bands.

```sql
SELECT countif(band='Night') AS night_orders, count(*) AS deliveries,
       round(100.0*countif(band='Night')/count(*),2) AS night_pct
FROM sales;
```

## Q04 | Average gross order value, INR

| band | aov |
| --- | --- |
| Day | 575.30 |
| Night | 475.08 |

Use gross GMV before discounts and refunds. Each delivery has equal weight.

```sql
SELECT band, round(avg(gmv),2) AS aov
FROM sales GROUP BY band ORDER BY band;
```

## Q05 | On-time delivery rate

| band | on_time | deliveries | on_time_pct |
| --- | --- | --- | --- |
| Day | 96,136 | 144,383 | 66.58% |
| Night | 23,566 | 29,343 | 80.31% |

Equality counts as on time. Compare actual and promised minutes on each delivery.

```sql
SELECT band, countif(delivered_minutes<=promised_minutes) AS on_time,
       count(*) AS deliveries,
       round(100.0*countif(delivered_minutes<=promised_minutes)/count(*),2) AS on_time_pct
FROM sales GROUP BY band ORDER BY band;
```

## Q06 | Contribution per delivery including idle store-nights, INR

| band | deliveries | cm_per_order |
| --- | --- | --- |
| Day | 144,383 | 97.17 |
| Night | 29,343 | -21.52 |

Use 22% of (GMV less discount) plus fees less rider and packaging costs. Subtract the entire enabled-store calendar once, including idle nights. Refund liability is unspecified. See the Phase 2 sensitivity analysis.

```sql
SELECT band, sum(n) AS deliveries, round(sum(cm)/nullif(sum(n),0),2) AS cm_per_order
FROM city_cm GROUP BY band ORDER BY band;
```

## Q07 | Lowest night contribution per delivery, INR

| city | deliveries | cm_per_order |
| --- | --- | --- |
| Hyderabad | 5,061 | -52.14 |

Rank unrounded city contribution per night delivery. Total loss answers a different question.

```sql
SELECT city, n AS deliveries, round(cm/n,2) AS cm_per_order
FROM city_cm WHERE band='Night' AND n>0
QUALIFY rank() OVER (ORDER BY cm/n)=1 ORDER BY city;
```

## Q08 | Repeat rate among night customers

| repeat_buyers | night_buyers | repeat_pct |
| --- | --- | --- |
| 7,687 | 8,968 | 85.72% |

Count distinct buyers after grouping by customer. Two deliveries on the same night qualify.

```sql
WITH buyers AS (
  SELECT customer_id, count(*) AS orders
  FROM sales WHERE band='Night' GROUP BY customer_id
)
SELECT countif(orders>=2) AS repeat_buyers, count(*) AS night_buyers,
       round(100.0*countif(orders>=2)/count(*),2) AS repeat_pct
FROM buyers;
```

## Q09 | Refunded GMV as a share of gross GMV

| band | refunded | gross | refund_pct |
| --- | --- | --- | --- |
| Day | 1,503,782.75 | 83,063,651.18 | 1.81% |
| Night | 378,998.28 | 13,940,154.26 | 2.72% |

Divide total refunded rupees by gross GMV. Counting refunded orders would measure frequency.

```sql
SELECT band, sum(refund_amount) AS refunded, sum(gmv) AS gross,
       round(100.0*sum(refund_amount)/sum(gmv),2) AS refund_pct
FROM sales GROUP BY band ORDER BY band;
```

## Q10 | Extra event copies removed before any filtering

| duplicates |
| --- |
| 3,702 |

The audit verified normalized copies agree. Keep the refund suffix so a legitimate refund remains a distinct event.

```sql
SELECT count(*)-count(DISTINCT order_id) AS duplicates
FROM read_csv('data/raw/orders.csv', all_varchar=true);
```

## Q11 | Raw UTC timestamps including duplicates and tests

| utc_rows |
| --- |
| 102,224 |

Count raw Z suffixes before deduplication or exclusions. The source-system check independently agrees.

```sql
SELECT countif(ends_with(created_at,'Z')) AS utc_rows
FROM read_csv('data/raw/orders.csv', all_varchar=true);
```

## Q12 | Night orders per assigned customer and relative lift

| experiment_group | assigned | zero_orders | night_orders | orders_per_user | lift_pct |
| --- | --- | --- | --- | --- | --- |
| control | 20,902 | 16,476 | 13,589 | 0.650129 | baseline |
| free_delivery | 21,098 | 16,556 | 15,754 | 0.746706 | 14.85% |

Start with all assigned users and count matched order IDs. Keeping the night filter in the join preserves zeros. Lift uses unrounded group means relative to control. Statistical inference belongs to Phase 4.

```sql
WITH users AS (
  SELECT a.experiment_group, a.customer_id, count(s.order_id) AS orders
  FROM 'data/raw/experiment_assignment.csv' a
  LEFT JOIN sales s ON a.customer_id=s.customer_id AND s.band='Night'
  GROUP BY a.experiment_group, a.customer_id
), arms AS (
  SELECT experiment_group, count(*) AS assigned, countif(orders=0) AS zero_orders,
         sum(orders) AS night_orders, avg(orders) AS rate
  FROM users GROUP BY experiment_group
)
SELECT experiment_group, assigned, zero_orders, night_orders,
       round(rate,6) AS orders_per_user,
       CASE WHEN experiment_group='free_delivery' THEN
         round(100*(rate/nullif(max(rate) FILTER (WHERE experiment_group='control') OVER (),0)-1),2)
       END AS lift_pct
FROM arms ORDER BY experiment_group;
```
