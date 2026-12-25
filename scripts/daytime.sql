-- Customer is the unit. Parameters are fixed to the v1.1 launch calendar.
create view orders as select *,order_date-date '2026-09-28' as t
 from 'data/processed/economics.parquet';
create view roster as select a.customer_id,experiment_group as arm,city,
 date '2026-09-28'-signup_date as tenure
 from 'data/raw/experiment_assignment.csv' a join 'data/raw/customers.csv' using(customer_id);
create table people as
with agg as (
 select r.customer_id,r.city,r.arm,r.tenure,
 min(t) filter(where band='Night') as first_night,
 countif(t< -28 and band='Day') as pre_first,
 countif(t between -28 and -1 and band='Day') as pre_last,
 countif(t>=28 and band='Day') as post_last,
 countif(t>=0 and t<28 and band='Day') as post_first,
 count(distinct order_date) filter(where band='Day' and t>=0) as shopping_days,
 count(order_id) filter(where t<0 and band='Day') as pre_orders,
 count(order_id) filter(where t>=0 and band='Day') as day_orders,
 count(order_id) filter(where t>=0 and band='Night') as night_orders,
 coalesce(sum(gmv) filter(where t<0),0) as pre_gmv,
 coalesce(sum(gmv) filter(where t<0 and t>=-28),0) as prior4_gmv,
 coalesce(sum(gmv) filter(where t>=28 and band='Day'),0) as last4_gmv,
 coalesce(sum(cm_sheet) filter(where t<0),0) as pre_cm,
 coalesce(sum(gmv) filter(where t>=0 and band='Day'),0) as day_gmv,
 coalesce(sum(gmv) filter(where t>=0 and band='Night'),0) as night_gmv,
 coalesce(sum(refund_amount) filter(where t>=0 and band='Day'),0) as day_refunds,
 coalesce(sum(refund_amount) filter(where t>=0),0) as refunds,
 coalesce(sum(discount) filter(where t>=0 and band='Day'),0) as day_discount,
 coalesce(sum(delivery_fee) filter(where t>=0 and band='Day'),0) as day_fees,
 coalesce(sum(cm_sheet) filter(where t>=0 and band='Day'),0) as day_cm,
 coalesce(sum(cm_sheet) filter(where t>=0 and band='Night'),0) as night_cm,
 coalesce(sum(variable_cm) filter(where t>=0 and band='Night'),0) as night_variable
 from roster r left join orders o using(customer_id) group by r.customer_id,r.city,r.arm,r.tenure
)
select * replace(coalesce(pre_first,0) as pre_first,coalesce(pre_last,0) as pre_last,
 coalesce(post_first,0) as post_first,coalesce(post_last,0) as post_last),
 if(night_orders>0,'Night','No night') cohort,
 case when night_orders>0 and day_orders>0 then 'Both'
 when night_orders>0 then 'Night only' when day_orders>0 then 'Day only' else 'Inactive' end segment,
 day_gmv-day_refunds day_net, day_gmv-day_refunds-day_discount+day_fees day_checkout,
 day_orders+night_orders total_orders, day_gmv+night_gmv total_gmv,
 day_cm+night_cm total_cm, day_cm+night_cm-0.22*refunds reversed_cm,
 day_cm+night_cm-refunds full_cm
from agg;

create view profiles as
select case when grouping(cohort)=0 then 'cohort' when grouping(segment)=0 then 'segment' else 'network' end as level_name,
 coalesce(cohort,segment,'All') as label,count(*) users,countif(day_orders>0) day_buyers,
 countif(day_orders>=2) repeat_day,countif(pre_orders>0) prior_buyers,
 countif(total_cm>0) positive_customers,
 sum(pre_orders) pre_orders,sum(day_orders) day_orders,sum(night_orders) night_orders,
 sum(day_gmv) day_gmv,sum(day_net) day_net,sum(day_checkout) day_checkout,sum(total_gmv) total_gmv,
 sum(day_cm) day_cm,sum(night_cm) night_cm,sum(total_cm) total_cm,sum(night_variable) night_variable,
 sum(reversed_cm) reversed_cm,sum(full_cm) full_cm,
 avg(pre_orders) pre_frequency,avg(day_orders) frequency,avg(shopping_days) active_days,
 avg(pre_gmv) pre_spend,avg(day_gmv) spend,avg(day_net) net_spend,avg(day_checkout) checkout,
 sum(day_gmv)/nullif(sum(day_orders),0) aov,
 avg(pre_cm) pre_unit,avg(day_cm) day_unit,avg(night_cm) night_unit,avg(total_cm) combined_unit,
 median(day_gmv) median_spend,median(day_orders) median_orders,median(total_cm) median_cm
 from people group by grouping sets ((cohort),(segment),()) order by level_name,label;

create view mix as
select city,cohort,count(*) users,avg(pre_orders) pre_orders,avg(day_orders) day_orders,
 avg(day_gmv) day_gmv,avg(day_cm) day_cm,avg(night_cm) night_cm,avg(total_cm) combined_cm
from people group by all order by city,cohort;

create view transitions as
select cohort,if(pre_orders>0,'Prior buyer','No prior order') prior_status,
 count(*) users,countif(day_orders>0) day_buyers,countif(day_orders>pre_orders) increased,
 countif(day_orders=pre_orders) unchanged,countif(day_orders<pre_orders) decreased,
 avg(pre_orders) pre_orders,avg(day_orders) day_orders,avg(day_gmv) day_gmv
 from people group by all order by cohort,prior_status;

create view weekly as
with groups as (select cohort,count(*) users from people group by cohort),
 d as (select cohort,(t+56)//7+1 wk,count(*) orders,sum(gmv) gmv,sum(cm_sheet) cm
 from people join orders using(customer_id) where band='Day' group by all)
 select wk,cohort,users,orders,orders/users frequency,gmv/users spend,cm/users contribution
 from d join groups using(cohort) order by wk,cohort;
