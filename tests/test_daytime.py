"""Recompute cohort membership and economics from original files without DuckDB."""
import csv, unittest
from decimal import Decimal as D
from datetime import datetime,timedelta
from collections import Counter
from pathlib import Path

def read(path):
    with open(path+'.csv',newline='') as f:
        yield from csv.DictReader(f)

class Daytime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p={r['label']:r for r in read('reports/daytime/profiles')}
        cls.c={(r['contrast'],r['metric']):r for r in read('reports/daytime/comparisons')}
        assigned={r['customer_id']:r['experiment_group'] for r in read('data/raw/experiment_assignment')}
        users={k:Counter() for k in assigned}
        refunds={r['order_id'][:-2]:-D(r['gmv']) for r in read('data/raw/orders') if r['status']=='REFUNDED'}
        rates={int(r['hour']):D(r['rider_cost_per_order']) for r in read('data/raw/cost_rider_by_hour')}
        seen=set()
        for r in read('data/raw/orders'):
            key=r['order_id']
            if key in seen or r['status']!='DELIVERED' or r['is_test']=='True':
                continue
            seen.add(key)
            dt=datetime.fromisoformat(r['created_at'].rstrip('Z'))
            if r['source_system']=='legacy_pos':
                dt+=timedelta(minutes=330)
            u=users[r['customer_id']]
            if dt<datetime(2026,9,28):
                u['pre_orders']+=1
                continue
            g=D(r['gmv'])
            fee=D(r['delivery_fee'])
            discount=D(r['discount'])
            u['total_gmv']+=g
            if dt.hour<4:
                u['night_orders']+=1
                u['early']+=int(dt<datetime(2026,10,26))
                u['night_variable']+=D('.22')*(g-discount)+fee-7-rates[dt.hour]
            else:
                u['day_orders']+=1
                u['day_gmv']+=g
                u['day_net']+=g-refunds.get(key,0)
                u['day_checkout']+=g-discount+fee-refunds.get(key,0)
                u['day_cm']+=D('.22')*(g-discount)+fee-7-rates[dt.hour]
        cls.users=users
        cls.groups={'Night':[u for u in users.values() if u['night_orders']],
                    'No night':[u for u in users.values() if not u['night_orders']]}
    def test_groups(self):
        for label,group in self.groups.items():
            for k in 'day_orders pre_orders night_orders day_gmv day_net day_checkout total_gmv day_cm night_variable'.split():
                self.assertEqual(sum(u[k] for u in group),D(self.p[label][k]),(label,k))
            self.assertEqual(len(group),int(self.p[label]['users']))
        self.assertEqual(sum(u['early']>0 for u in self.users.values()),int(self.c['early_minus_other','post_last']['n_left']))
    def test_segments(self):
        labels=['Both','Day only','Night only','Inactive']
        for k in ['users','day_orders','night_orders','total_cm','reversed_cm','full_cm']:
            self.assertEqual(sum(D(self.p[l][k]) for l in labels),D(self.p['All'][k]))
        self.assertEqual(sum(1 for u in self.groups['Night'] if u['day_orders']),7740)
        self.assertEqual(sum(1 for u in self.groups['Night'] if u['pre_orders'] and not u['day_orders']),743)
    def test_costs(self):
        for label,g in self.groups.items():
            cm=sum(u['day_cm']+u['night_variable'] for u in g)
            if label=='Night':
                cm-=16*56*2300
            self.assertEqual(cm,D(self.p[label]['total_cm']))
        for r in read('reports/summary'):
            if r['market']=='All':
                self.assertEqual(D(r['cm_sheet']),D(self.p['All'][r['band'].lower()+'_cm']))
    def test_trends(self):
        w=list(read('reports/daytime/weekly'))
        self.assertEqual(len(w),32)
        for label in self.groups:
            for pre,col in [(True,'pre_orders'),(False,'day_orders')]:
                self.assertEqual(sum(int(r['orders']) for r in w if r['cohort']==label and (int(r['wk'])<=8)==pre),int(self.p[label][col]))
        a,b=self.groups.values()
        def change(g):
            return sum(u['day_orders']-u['pre_orders'] for u in g)/len(g)
        self.assertAlmostEqual(change(a)-change(b),float(self.c['night_minus_no_night','change_orders']['difference']))
    def test_policy(self):
        self.assertAlmostEqual(float(self.c['free_minus_control','policy_cm']['difference']),-7.4650298641)
        self.assertAlmostEqual(float(self.c['free_minus_control','day_orders']['difference']),.03262988521)
if __name__=='__main__':
    unittest.main(verbosity=2)
