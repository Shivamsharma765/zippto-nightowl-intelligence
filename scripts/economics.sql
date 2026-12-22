-- x and d come from the audited normalization in checks.sql.
create table refunds as
select r.order_id refund_id,d.order_id,r.ist refunded_at_ist,d.ist placed_at_ist,
 r.gmv signed_gmv,-r.gmv refund_amount,-r.gmv>d.gmv-d.discount exceeds_discounted
from x r join d on r.order_id=d.order_id||'-R'
where r.rn=1 and not r.is_test and r.status='REFUNDED';

create table clean as
with amounts as (
 select order_id,count(*) refund_count,sum(refund_amount)::decimal(14,2) refund_amount
 from refunds group by order_id
)
select d.order_id,d.customer_id,d.store_id,d.rider_id,d.canonical city,
 d.ist placed_at_ist,d.ist::date order_date,hour(d.ist) order_hour,
 if(d.night,'Night','Day') band,d.launched since_launch,d.night_enabled,
 d.status,d.is_test,d.gmv,d.discount,d.delivery_fee,d.promo_code,
 d.promised_minutes,d.delivered_minutes,d.delivered_minutes<=d.promised_minutes on_time,
 coalesce(a.refund_count,0) refund_count,coalesce(a.refund_amount,0) refund_amount,
 d.gmv-coalesce(a.refund_amount,0) net_gmv,coalesce(a.refund_amount,0)>d.gmv-d.discount refund_review,
 c.signup_date,e.experiment_group,e.assigned_at
from d left join amounts a using(order_id)
left join customers c using(customer_id)
left join experiment_assignment e using(customer_id);

create table nights as
with volume as (
 select store_id,order_date,count(*) n from clean where since_launch and band='Night' group by all
)
select s.store_id,s.city,dt::date order_date,coalesce(v.n,0) orders,
 k.fixed_cost,if(v.n is null,k.fixed_cost,0) idle_cost
from stores s cross join generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) g(dt)
cross join rates k left join volume v on v.store_id=s.store_id and v.order_date=dt
where s.night_enabled;

-- Divide the fixed expense in ten-thousandths of INR. Distribute remainder deterministically.
create table economics as
with ranked as (
 select *,row_number() over(partition by store_id,order_date,band order by order_id) pos from clean
), costs as (
 select a.* exclude(pos),k.margin_rate*(a.gmv-a.discount)+a.delivery_fee net_revenue,
 h.rider_cost_per_order rider_cost,k.packaging packaging_cost,
 case when a.band='Day' then 0 else
 ((n.fixed_cost*10000)::bigint // n.orders +
 if(a.pos<=((n.fixed_cost*10000)::bigint % n.orders),1,0))*0.0001 end store_cost,
 k.margin_rate*a.refund_amount refund_margin
 from ranked a cross join rates k
 left join cost_rider_by_hour h on a.order_hour=h.hour
 left join nights n on a.store_id=n.store_id and a.order_date=n.order_date and a.band='Night'
)
select *,net_revenue-rider_cost-packaging_cost variable_cm,
 variable_cm-store_cost cm_sheet,cm_sheet-refund_margin cm_reversed,
 cm_sheet-refund_amount cm_full_loss
from costs;

-- Include idle costs even if a city has no night deliveries.
create view contributions as
select city,band,1 qty,gmv,discount,delivery_fee,refund_amount,net_gmv,net_revenue,
 rider_cost,packaging_cost,store_cost,0 idle_cost,variable_cm,cm_sheet,cm_reversed,cm_full_loss
from economics where since_launch
union all
select city,'Night',0,0,0,0,0,0,0,0,0,idle_cost,idle_cost,0,-idle_cost,-idle_cost,-idle_cost
from nights where orders=0;

create table summary as
with totals as (
 select coalesce(city,'All') market,band,sum(qty) orders,sum(gmv) gross_gmv,
 sum(discount) discounts,sum(delivery_fee) fees,sum(refund_amount) refunds,
 sum(net_gmv) net_gmv,sum(net_revenue) revenue,sum(rider_cost) rider,
 sum(packaging_cost) packaging,sum(store_cost) store_cost,sum(idle_cost) idle_cost,
 sum(variable_cm) before_store,sum(cm_sheet) cm_sheet,sum(cm_reversed) cm_reversed,
 sum(cm_full_loss) cm_full_loss
 from contributions group by grouping sets ((city,band),(band))
)
select *,round(cm_sheet/nullif(orders,0),2) sheet_per_order,
 round(cm_reversed/nullif(orders,0),2) reversed_per_order,
 round(cm_full_loss/nullif(orders,0),2) full_loss_per_order from totals;

create view unit_bridge as
select market,band,orders,round(gross_gmv/orders,2) gmv,round(discounts/orders,2) discount,
 round(fees/orders,2) fee,round(refunds/orders,2) refund,round(revenue/orders,2) revenue,
 round(rider/orders,2) rider,round(packaging/orders,2) packaging,
 round(before_store/orders,2) before_store,round(store_cost/orders,2) store_cost,
 sheet_per_order,reversed_per_order,full_loss_per_order
from summary;
