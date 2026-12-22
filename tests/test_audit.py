"""Regression checks for the supplied v1.1 snapshot. Run after audit."""
import csv,unittest,duckdb
from pathlib import Path

def read(name):
    with open('reports/'+name+'.csv',encoding='utf8') as f:
        return list(csv.DictReader(f))

class Audit(unittest.TestCase):
    def test_snapshot(self):
        with open('tests/v11.csv') as f:
            self.assertEqual(read('inventory'),list(csv.DictReader(f)))
        for row in read('schema'):
            expected={'promo_code':280899,'delivered_minutes':18921}.get(row['column'],0)
            self.assertEqual(int(row['nulls']),expected)

    def test_conservation(self):
        counts=dict(duckdb.sql("select disposition,count(*) from 'data/private/ledger.parquet' group by all").fetchall())
        self.assertEqual(counts,dict(duplicate=3702,test=900,cancelled=8661,refund=10005,delivery=316981))
        self.assertEqual(sum(counts.values()),340249)
        for r in read('flow'):
            self.assertEqual(int(r['raw_rows']),int(r['extra'])+int(r['retained_keys']))

    def test_duplicates_and_flags(self):
        f=read('flags')[0]
        self.assertEqual(int(f['normalized_unique']),int(f['total'])-int(f['extra']))
        for k in 'bad_format sign_error missing_error test_disagreement promo_error'.split():
            self.assertEqual(f[k],'0',k)
        self.assertEqual((f['utc_rows'],f['city_changes']),('102224','102359'))
        self.assertTrue(all(r['is_test']=='True' for r in read('anomalies')))
        self.assertEqual(len(set(r['spelling'] for r in read('cities'))),13)
        self.assertEqual(len(read('cities')),13)

    def test_relationships(self):
        for k,v in read('integrity')[0].items():
            self.assertEqual(int(v),917 if k=='missing_customers' else 0,k)
        r=read('refund_checks')[0]
        self.assertEqual(r['parents'],r['refunds'])
        for k in 'orphan mismatch excessive other_delay nonzero_charges'.split():
            self.assertEqual(r[k],'0')
        with open('data/private/review.csv') as f:
            self.assertEqual(len(list(csv.DictReader(f))),275)

    def test_time(self):
        self.assertEqual(read('coverage')[0],dict(store_nights='896',empty_nights='0'))
        r=read('exceptions')[0]
        self.assertEqual(r['dates'],'112')
        for k in 'early_night disabled_night before_signup charged_treatment free_control daytime_night_code'.split():
            self.assertEqual(r[k],'0')
        self.assertEqual(duckdb.sql("""select count(*) from 'data/private/ledger.parquet'
        where (source_system='legacy_pos' and ist<>timezone('Asia/Kolkata',created_at::timestamptz))
           or (source_system='app' and ist<>created_at::timestamp)""").fetchone()[0],0)

    def test_independent_csv_counts(self):
        ids=set()
        deliveries=set()
        utc=rows=0
        with open('data/raw/orders.csv',newline='') as f:
            for r in csv.DictReader(f):
                rows+=1
                utc+=r['created_at'].endswith('Z')
                ids.add(r['order_id'])
                if r['status']=='DELIVERED' and r['is_test']=='False':
                    deliveries.add(r['order_id'])
        self.assertEqual((rows-len(ids),utc,len(deliveries)),(3702,102224,316981))

if __name__=='__main__':
    unittest.main()
