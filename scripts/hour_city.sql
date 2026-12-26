SELECT city, CASE WHEN order_hour < 4 THEN '00–03'
 WHEN order_hour < 6 THEN '04–05' WHEN order_hour < 22 THEN '06–21' ELSE '22–23' END AS hours_ist,
 count(*) AS orders, avg(gmv) AS gmv, avg(discount) AS discount,
 avg(delivery_fee) AS fee, avg(net_revenue) AS revenue, avg(rider_cost) AS rider,
 avg(packaging_cost) AS packaging, avg(store_cost) AS store, avg(cm_sheet) AS cm
FROM 'data/processed/economics.parquet' WHERE since_launch GROUP BY 1,2 ORDER BY 1,2
