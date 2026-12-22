-- Run from the project root in DuckDB after scripts/build.py.
create or replace temp view fact as from 'data/processed/economics.parquet' where since_launch;
select band,sum(refund_count) refunds,countif(refund_review) review_count,
       sum(refund_amount) refunded,sum(net_gmv) net_gmv from fact group by band;

with by_night as (
 select n.store_id,n.order_date,n.orders,n.fixed_cost,
        coalesce(sum(f.variable_cm),0) before_cost
 from 'data/processed/nights.parquet' n left join fact f
   on n.store_id=f.store_id and n.order_date=f.order_date and f.band='Night'
 group by all
)
select countif(before_cost>fixed_cost) profitable_nights,count(*) store_nights,
 avg(orders) actual_volume,sum(fixed_cost)/sum(before_cost)-1 required_growth,
 avg(fixed_cost)*sum(orders)/sum(before_cost) break_even_volume
from by_night;

-- First refunded night purchase with both a promotion and a delivery charge.
select f.order_id,f.placed_at_ist,r.refunded_at_ist,f.store_id,n.orders,f.gmv,f.discount,
 f.refund_amount,f.net_gmv,f.delivery_fee,f.net_revenue,f.rider_cost,f.packaging_cost,
 f.store_cost,f.cm_sheet,f.cm_reversed,f.cm_full_loss
from fact f join 'data/processed/refunds.parquet' r using(order_id)
join 'data/processed/nights.parquet' n on n.store_id=f.store_id and n.order_date=f.order_date
where f.band='Night' and f.discount>0 and f.delivery_fee>0 order by f.order_id limit 1;
