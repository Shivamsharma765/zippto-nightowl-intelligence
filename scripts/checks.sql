create table x as
with base as (
 select o.*,s.city canonical,s.night_enabled,ends_with(created_at,'Z') utc_flag,
 created_at::timestamp + if(utc_flag,interval 330 minute,interval 0 minute) ist,
 hour(ist)<4 night,ist>=timestamp '2026-09-28' launched,
 row_number() over(partition by order_id order by source_system,o.city,created_at) rn
 from orders o left join stores s using(store_id)
) from base;
create view d as from x where rn=1 and not is_test and status='DELIVERED';
create view flags as select count(*) total,countif(utc_flag) utc_rows,
 countif(not ((source_system='legacy_pos' and regexp_full_match(created_at,'[0-9-]+T[0-9:]+Z')) or
 (source_system='app' and regexp_full_match(created_at,'[0-9-]+ [0-9:]+')))) bad_format,
 countif(ist::date<>created_at::timestamp::date) changed_date,
 countif(night<>(hour(created_at::timestamp)<4)) changed_band,
 countif(launched<>(created_at::timestamp>=timestamp '2026-09-28')) changed_launch,
 countif(city<>canonical) city_changes,countif(is_test) tests,
 countif(is_test<>(starts_with(order_id,'T') and customer_id='C_TEST_QA' and gmv=1)) test_disagreement,
 countif(gmv<0) negative,countif((gmv<0)<>(status='REFUNDED')) sign_error,
 countif((delivered_minutes is null)<>(status<>'DELIVERED')) missing_error,
 countif(discount<0 or discount>abs(gmv) or delivery_fee<0 or promised_minutes<=0 or delivered_minutes<=0 or gmv=0) bad_values,
 countif((promo_code is null)<>(discount=0)) promo_error,
 countif(rn>1) extra,
 (select count(*) from (select distinct * from orders)) exact_unique,
 (select count(*) from (select distinct * exclude(city,source_system,created_at,rn,utc_flag) from x)) normalized_unique,
 (select count(*) from (select order_id from x group by all having count(distinct source_system)>1)) mixed_source_ids,
 (select max(rn) from x) max_copies
 from x;
create view cities as select canonical,'['||city||']' spelling,count(*) raw_rows from x group by all;
create view flow as select status,is_test,count(*) raw_rows,countif(rn>1) extra,countif(rn=1) retained_keys,countif(utc_flag) utc_rows,countif(delivered_minutes is null) null_minutes from x group by all;
create view refund_checks as select count(*) refunds,count(distinct d.order_id) parents,
 countif(d.order_id is null) orphan,countif(r.customer_id<>d.customer_id or r.store_id<>d.store_id or r.rider_id<>d.rider_id) mismatch,
 countif(-r.gmv>d.gmv) excessive,countif(-r.gmv=d.gmv) full_amount,
 countif(r.ist<>d.ist+interval 6 hour) other_delay,countif(r.night<>d.night) different_band,
 countif(r.launched<>d.launched) crossed_launch,countif(r.ist>=timestamp '2026-11-23') past_end,
 countif(r.discount<>0 or r.delivery_fee<>0) nonzero_charges
 from x r left join d on r.order_id=d.order_id||'-R' where r.rn=1 and r.status='REFUNDED';
create view coverage as
with grid as (select store_id,dt from stores cross join generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) g(dt) where night_enabled),
occupied as (select distinct store_id,ist::date dt from d where night and launched)
select count(*) store_nights,countif(o.store_id is null) empty_nights from grid left join occupied o using(store_id,dt);
create view integrity as select countif(c.customer_id is null) missing_customers,
 countif(c.customer_id is null and not is_test) non_test_missing,
 countif(r.rider_id is null) missing_riders,countif(canonical is null) missing_stores,
 countif(r.city<>canonical) rider_city_diff,countif(c.city<>canonical) customer_city_diff,
 countif(ist::date<c.signup_date) before_signup,
 countif(h.hour is null) missing_cost,
 (select count(*) from customers full join experiment_assignment a using(customer_id)
 where a.customer_id is null or customers.customer_id is null or assigned_at<>date '2026-09-28' or experiment_group not in ('control','free_delivery')) assignment_errors,
 (select count(*) from customers where signup_date>date '2026-09-28') signed_after_assignment
 from x left join customers c using(customer_id) left join riders r using(rider_id)
 left join cost_rider_by_hour h on h.hour=hour(x.ist);
create view exceptions as select count(*) candidate_deliveries,min(ist) first_ist,max(ist) last_ist,count(distinct ist::date) dates,
 countif(night and not launched) early_night,countif(night and not night_enabled) disabled_night,
 countif(ist::date<signup_date) before_signup,countif(ist::time=time '04:00:00') at_four,
 countif(promo_code='NIGHT15' and not night) daytime_night_code,
 countif(night and launched and experiment_group='free_delivery' and delivery_fee>0) charged_treatment,
 countif(night and launched and experiment_group='control' and delivery_fee=0) free_control
 from d left join customers using(customer_id) left join experiment_assignment using(customer_id);
create view anomalies as select status,is_test,count(*) raw_rows,countif(rn=1) unique_ids,countif(discount>abs(gmv)) high_discount,countif(delivery_fee<0) negative_fee,countif(discount<0) negative_discount,min(gmv) min_gmv,max(discount) max_discount from x where discount<0 or discount>abs(gmv) or delivery_fee<0 or promised_minutes<=0 or delivered_minutes<=0 or gmv=0 group by all;
create view timing as select countif(-r.gmv>d.gmv-d.discount) exceeds_discounted,countif(r.ist::date<>d.ist::date) changed_day,countif(r.ist::date<>d.ist::date and r.night) next_night from x r join d on r.order_id=d.order_id||'-R' where r.rn=1;
create view ledger as select order_id,rn,source_system,created_at,ist,city,canonical,status,is_test,
 case when rn>1 then 'duplicate'
 when is_test then 'test'
 when status='CANCELLED' then 'cancelled'
 when status='REFUNDED' then 'refund'
 when status='DELIVERED' then 'delivery' else 'review' end disposition,
 case when status='REFUNDED' then regexp_replace(order_id,'-R$','') end parent_id
 from x;
