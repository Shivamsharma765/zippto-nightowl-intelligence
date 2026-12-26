"""M5. Calculate distinct repeat buyers for each supported slice before publishing."""
from collections import Counter, defaultdict
import duckdb

def segments():
    db=duckdb.connect()
    db.execute("""
    create temp table base as
    select e.city, 'Store '||lpad(cast(dense_rank() over(partition by e.city order by e.store_id) as varchar),2,'0') as location,
           1+(e.order_date-date '2026-09-28')//7 as wk,
           case when order_hour<4 then '00–03' when order_hour<6 then '04–05'
                when order_hour<22 then '06–21' else '22–23' end as hours,
           case a.experiment_group when 'control' then 'Control' when 'free_delivery' then 'Free delivery' end as arm,
           e.customer_id,gmv,refund_amount,net_revenue,rider_cost,packaging_cost,on_time,store_cost
    from 'data/processed/economics.parquet' e
    join 'data/raw/experiment_assignment.csv' a using(customer_id)
    where since_launch
    """)
    assert db.sql("select count(*),count(arm),count(distinct customer_id) from base").fetchone()[:2]==(173726,173726)
    # Store-night costs have already been allocated across that night's orders.
    assert db.sql("select count(*) from 'data/processed/nights.parquet' where orders=0").fetchone()[0]==0, 'Handle unallocated idle nights before release'
    table=db.sql("""select city,location,wk,hours,arm,count(*),sum(gmv),sum(refund_amount),
        sum(net_revenue),sum(rider_cost),sum(packaging_cost),countif(on_time),sum(store_cost)
        from base group by all order by 1,2,3,4,5""").fetchall()
    assert min(a[5] for a in table)>1
    weeks=defaultdict(list)
    for city,store,w,h,arm,buyer in db.sql('select city,location,wk,hours,arm,customer_id from base').fetchall():
        weeks[w].append((city,store,h,arm,buyer))
    # Increment each buyer once on their second delivery. Never sum weekly unique counts.
    repeats={}
    for start in range(1,9):
        buyers=defaultdict(Counter)
        twice=Counter()
        for end in range(start,9):
            for city,store,h,arm,buyer in weeks[end]:
                for scope in ('All cities',city,city+'/'+store):
                    for window in ([h] if h=='00–03' else [h,'Day']):
                        for group in (arm,'All groups'):
                            key=(scope,window,group)
                            buyers[key][buyer]+=1
                            if buyers[key][buyer]==2:
                                twice[key]+=1
            for k,counts in buyers.items():
                arr=repeats.setdefault('|'.join(k),[None]*36)
                arr[(start-1)*(18-start)//2+end-start]=[twice[k],len(counts)]
    assert repeats['All cities|00–03|All groups'][7]==[7687,8968]
    return dict(rows=[list(a[:5])+[float(v) for v in a[5:]] for a in table],repeats=dict(sorted(repeats.items())))
