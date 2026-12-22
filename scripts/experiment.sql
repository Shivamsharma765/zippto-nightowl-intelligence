CREATE VIEW a AS FROM 'data/raw/experiment_assignment.csv';
CREATE VIEW c AS FROM 'data/raw/customers.csv';
CREATE VIEW e AS FROM 'data/processed/economics.parquet';
CREATE TABLE u AS
WITH events AS (
 SELECT *, (order_date - date '2026-09-28') // 7 + 1 AS wk,
        since_launch AND band='Night' AS nt,
        since_launch AND band='Day' AS dy
 FROM e
)
SELECT a.customer_id, a.experiment_group AS arm,c.city,
 date '2026-09-28' - c.signup_date AS tenure,
 coalesce(countif(NOT since_launch),0) AS pre_orders,
 coalesce(sum(gmv) FILTER(WHERE NOT since_launch),0) AS pre_gmv,
 coalesce(sum(variable_cm) FILTER(WHERE NOT since_launch),0) AS pre_cm,
 coalesce(countif(nt),0) AS orders, coalesce(countif(dy),0) AS day_orders,
 coalesce(countif(nt AND wk=1),0) AS w1, coalesce(countif(nt AND wk=2),0) AS w2,
 coalesce(countif(nt AND wk=3),0) AS w3, coalesce(countif(nt AND wk=4),0) AS w4,
 coalesce(countif(nt AND wk=5),0) AS w5, coalesce(countif(nt AND wk=6),0) AS w6,
 coalesce(countif(nt AND wk=7),0) AS w7, coalesce(countif(nt AND wk=8),0) AS w8,
 coalesce(sum(gmv) FILTER(WHERE nt),0) AS gmv,
 coalesce(sum(discount) FILTER(WHERE nt),0) AS discounts,
 coalesce(sum(delivery_fee) FILTER(WHERE nt),0) AS fees,
 coalesce(sum(refund_amount) FILTER(WHERE nt),0) AS refunds,
 coalesce(sum(variable_cm) FILTER(WHERE nt),0) AS night_cm,
 coalesce(sum(variable_cm) FILTER(WHERE dy),0) AS day_cm,
 coalesce(sum(refund_amount) FILTER(WHERE dy),0) AS day_refunds
FROM a JOIN c USING(customer_id) LEFT JOIN events USING(customer_id)
GROUP BY a.customer_id,a.experiment_group,c.city,c.signup_date;
