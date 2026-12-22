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

-- Q01 | Cleaned deliveries across 16 weeks
SELECT count(*) AS deliveries FROM 'data/processed/clean.parquet';

-- Q02 | Net GMV by city since launch, INR
SELECT rank() OVER (ORDER BY sum(gmv-refund_amount) DESC) AS position,
       city, sum(gmv-refund_amount) AS net_gmv
FROM sales GROUP BY city ORDER BY position, city;

-- Q03 | Night share of deliveries
SELECT countif(band='Night') AS night_orders, count(*) AS deliveries,
       round(100.0*countif(band='Night')/count(*),2) AS night_pct
FROM sales;

-- Q04 | Average gross order value, INR
SELECT band, round(avg(gmv),2) AS aov
FROM sales GROUP BY band ORDER BY band;

-- Q05 | On-time delivery rate
SELECT band, countif(delivered_minutes<=promised_minutes) AS on_time,
       count(*) AS deliveries,
       round(100.0*countif(delivered_minutes<=promised_minutes)/count(*),2) AS on_time_pct
FROM sales GROUP BY band ORDER BY band;

-- Q06 | Contribution per delivery including idle store-nights, INR
SELECT band, sum(n) AS deliveries, round(sum(cm)/nullif(sum(n),0),2) AS cm_per_order
FROM city_cm GROUP BY band ORDER BY band;

-- Q07 | Lowest night contribution per delivery, INR
SELECT city, n AS deliveries, round(cm/n,2) AS cm_per_order
FROM city_cm WHERE band='Night' AND n>0
QUALIFY rank() OVER (ORDER BY cm/n)=1 ORDER BY city;

-- Q08 | Repeat rate among night customers
WITH buyers AS (
  SELECT customer_id, count(*) AS orders
  FROM sales WHERE band='Night' GROUP BY customer_id
)
SELECT countif(orders>=2) AS repeat_buyers, count(*) AS night_buyers,
       round(100.0*countif(orders>=2)/count(*),2) AS repeat_pct
FROM buyers;

-- Q09 | Refunded GMV as a share of gross GMV
SELECT band, sum(refund_amount) AS refunded, sum(gmv) AS gross,
       round(100.0*sum(refund_amount)/sum(gmv),2) AS refund_pct
FROM sales GROUP BY band ORDER BY band;

-- Q10 | Extra event copies removed before any filtering
SELECT count(*)-count(DISTINCT order_id) AS duplicates
FROM read_csv('data/raw/orders.csv', all_varchar=true);

-- Q11 | Raw UTC timestamps including duplicates and tests
SELECT countif(ends_with(created_at,'Z')) AS utc_rows
FROM read_csv('data/raw/orders.csv', all_varchar=true);

-- Q12 | Night orders per assigned customer and relative lift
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
