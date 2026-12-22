import csv, sys, unittest, duckdb
from decimal import Decimal as D
from datetime import datetime,timedelta
from pathlib import Path

stage='--stage' in sys.argv
if stage:
    sys.argv.remove('--stage')
base=Path('data/staging' if stage else 'data/processed')
reports=base if stage else Path('reports')
db=duckdb.connect()
for t in ['clean','economics','nights','refunds']:
    db.execute(f"create view {t} as from '{base}/{t}.parquet'")
def one(q):
    return db.execute(q).fetchone()

class Validation(unittest.TestCase):
    def test_population(self):
        for t in ['clean','economics']:
            self.assertEqual(one(f"""select count(*),count(distinct order_id),countif(is_test or
              status<>'DELIVERED' or net_gmv<>gmv-refund_amount or net_gmv<0 or experiment_group is null
              or (band='Night')<>(order_hour<4) or since_launch<>(order_date>=date '2026-09-28')
              or on_time<>(delivered_minutes<=promised_minutes)) from {t}"""),(316981,316981,0))

    def test_refunds(self):
        self.assertEqual(one("""select count(*),count(distinct refund_id),countif(c.order_id is null
          or r.refund_id<>c.order_id||'-R' or r.placed_at_ist<>c.placed_at_ist
          or c.refund_amount<>-r.signed_gmv or c.refund_count<>1),
          countif(r.exceeds_discounted) from refunds r left join clean c using(order_id)"""),
          (10005,10005,0,275))
        self.assertEqual(one("""select sum(refund_count),sum(refund_amount)+(select sum(signed_gmv)
           from refunds) from clean"""),(10005,0))

    def test_costs(self):
        self.assertEqual(one("""select count(*) from economics where store_cost is null or
            rider_cost is null or (band='Day' and store_cost<>0) or packaging_cost<>7
            or net_revenue<>0.22*(gmv-discount)+delivery_fee
            or cm_sheet<>net_revenue-rider_cost-packaging_cost-store_cost
            or cm_reversed<>cm_sheet-0.22*refund_amount
            or cm_full_loss<>cm_sheet-refund_amount"""),(0,))
        self.assertEqual(one("""select count(*),sum(fixed_cost),countif(coalesce(n,0)<>orders
           or coalesce(allocated,0)+idle_cost<>fixed_cost or spread>0.0001)
           from nights full join (select store_id,order_date,count(*) n,sum(store_cost) allocated,
           max(store_cost)-min(store_cost) spread from economics where band='Night' group by all)
           using(store_id,order_date)"""),(896,2060800,0))

    def test_idle(self):
        with duckdb.connect() as sim:
            sim.execute(f"""create view clean as from '{base}/clean.parquet'
              where not (store_id='SBEN00' and order_date=date '2026-09-28' and band='Night');
              create view stores as from 'data/raw/stores.csv';
              create view cost_rider_by_hour as select hour,rider_cost_per_order::decimal(14,2)
                 rider_cost_per_order from 'data/raw/cost_rider_by_hour.csv';
              create view rates as select 0.22 margin_rate,7.00 packaging,2300.00 fixed_cost;""")
            sql=Path('scripts/economics.sql').read_text()
            sim.execute(sql[sql.index('create table nights'):])
            self.assertEqual(sim.execute("""select store_cost,idle_cost,before_store-cm_sheet
                from summary where market='All' and band='Night'""").fetchone(),(2060800,2300,2060800))

    def test_raw_csv_reconciliation(self):
        def rows(name):
            with open('data/raw/'+name+'.csv',newline='') as f:
                yield from csv.DictReader(f)
        stores={r['store_id']:r['city'] for r in rows('stores')}
        enabled=[r['city'] for r in rows('stores') if r['night_enabled']=='True']
        rates={int(r['hour']):D(r['rider_cost_per_order']) for r in rows('cost_rider_by_hour')}
        refunds={r['order_id'][:-2]:-D(r['gmv']) for r in rows('orders') if r['status']=='REFUNDED'}
        seen=set()
        totals={}
        for r in rows('orders'):
            key=r['order_id']
            if r['status']!='DELIVERED' or r['is_test']=='True' or key in seen:
                continue
            seen.add(key)
            t=datetime.fromisoformat(r['created_at'].replace('Z','+00:00'))
            if t.tzinfo:
                t=(t+timedelta(minutes=330)).replace(tzinfo=None)
            if t<datetime(2026,9,28):
                continue
            band='Night' if t.hour<4 else 'Day'
            for city in ('All',stores[r['store_id']]):
                a=totals.setdefault((city,band),[D(0)]*6)
                a[0]+=1
                a[1]+=D(r['gmv'])
                a[2]+=D(r['discount'])
                a[3]+=D(r['delivery_fee'])
                a[4]+=refunds.get(key,0)
                a[5]+=rates[t.hour]
        with (reports/'summary.csv').open() as f:
            for r in csv.DictReader(f):
                city,band=r['market'],r['band']
                n,g,d,fee,ref,rider=totals.pop((city,band))
                fixed=(len(enabled) if city=='All' else enabled.count(city))*56*2300 if band=='Night' else 0
                rev=D('.22')*(g-d)+fee
                cm=rev-rider-7*n-fixed
                for k,v in dict(orders=n,gross_gmv=g,discounts=d,fees=fee,refunds=ref,
                  net_gmv=g-ref,revenue=rev,rider=rider,packaging=7*n,store_cost=fixed,
                  cm_sheet=cm,cm_reversed=cm-D('.22')*ref,cm_full_loss=cm-ref).items():
                    self.assertEqual(D(r[k]),v,(city,band,k))
        self.assertFalse(totals)

if __name__=='__main__':
    unittest.main(verbosity=2)
