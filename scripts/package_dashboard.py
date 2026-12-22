"""Compile a portable, aggregate-only Streamlit entry point."""
from pathlib import Path
import csv,base64,zlib,io,duckdb,json
db=duckdb.connect()
table=db.sql("""
with s as (
 select city,store_id,1+(order_date-date '2026-09-28')//7 as week,band,
 count(*) orders,sum(gmv) gross,sum(refund_amount) refunds,
 sum(net_revenue) revenue,sum(rider_cost) rider,sum(packaging_cost) pack,
 countif(on_time) punctual
 from 'data/processed/economics.parquet' where since_launch group by all
), f as (
 select city,store_id,1+(order_date-date '2026-09-28')//7 as week,'Night' band,
 count(*) nights,sum(fixed_cost) overhead,countif(orders=0) idle
 from 'data/processed/nights.parquet' group by all
)
select city, 'Store '||lpad(cast(dense_rank() over(partition by city order by store_id) as varchar),2,'0') as location,
 week,band,coalesce(orders,0) orders,coalesce(gross,0) gross,coalesce(refunds,0) refunds,
 coalesce(revenue,0) revenue,coalesce(rider,0) rider,coalesce(pack,0) pack,coalesce(punctual,0) punctual,
 coalesce(nights,0) nights,coalesce(overhead,0) overhead,coalesce(idle,0) idle
 from s full join f using(city,store_id,week,band) order by city,location,week,band
""").df()
assert len(table)==352 and table.orders.min()>10 and table.orders.sum()==173726
assert table.overhead.sum()==2060800 and table.nights.sum()==896
for band,expected in [('Night',-631513.4296),('Day',14030313.7592)]:
    t=table[table.band==band]
    assert abs((t.revenue-t.rider-t.pack-t.overhead).sum()-expected)<.001
weeks=list(csv.DictReader(open('reports/experiment/weekly.csv')))
assert len(weeks)==8
metrics={k:[float(w[k]) for w in weeks] for k in ['lift_pct','low_pct','high_pct','holm_p']}
blob=base64.b64encode(zlib.compress(table.to_csv(index=False,lineterminator='\n').encode(),9)).decode()
code=Path('dashboard/app.py.in').read_text(encoding='utf-8-sig')
Path('dashboard/app.py').write_text(code.replace('__BLOB__',blob).replace('__WEEKS__',json.dumps(metrics)),encoding='utf8')
print(len(blob),len(table),table.orders.min())
