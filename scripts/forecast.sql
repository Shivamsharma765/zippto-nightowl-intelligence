-- Rebuild all service dates from the fixed v1.1 analysis calendar.
create view n as select order_date,city,experiment_group,variable_cm,refund_amount,delivery_fee,
 cm_sheet from 'data/processed/economics.parquet'
 where band='Night' and since_launch and order_date between date '2026-09-28' and date '2026-11-22';
create view daily as
with calendar as (
 select d::date dt from generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) t(d)
), sales as (
 select order_date dt,count(*) orders,sum(variable_cm) contribution,sum(refund_amount) refunds,
 sum(delivery_fee) fees from n group by order_date
)
select dt,1+(dt-date '2026-09-28')//7 wk,coalesce(orders,0) orders,coalesce(contribution,0) contribution,
 coalesce(refunds,0) refunds,coalesce(fees,0) fees from calendar left join sales using(dt) order by dt;
create view history as select wk,min(dt) as week_start,max(dt) as week_end,sum(orders) orders,
 sum(contribution) variable_cm,sum(refunds) refunds,sum(fees) fees,
 sum(contribution)/sum(orders) unit_cm from daily group by wk order by wk;
create view recent as from n where order_date>=date '2026-10-26';
