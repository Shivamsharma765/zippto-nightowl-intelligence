"""Rebuild customer outcomes independently from raw rows and verify the reported estimates."""
import csv, unittest, math, statistics
from datetime import datetime,timedelta
from scipy.stats import t

def read(name):
    with open(name+'.csv',newline='') as f:
        yield from csv.DictReader(f)
def report(name):
    return list(read('reports/experiment/'+name))

class Experiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        arms={r['customer_id']:r['experiment_group'] for r in read('data/raw/experiment_assignment')}
        users={k:[0.]*11 for k in arms}
        rates={int(r['hour']):float(r['rider_cost_per_order']) for r in read('data/raw/cost_rider_by_hour')}
        seen=set()
        for r in read('data/raw/orders'):
            if r['order_id'] in seen or r['status']!='DELIVERED' or r['is_test']=='True':
                continue
            seen.add(r['order_id'])
            dt=datetime.fromisoformat(r['created_at'].rstrip('Z'))
            if r['created_at'].endswith('Z'):
                dt+=timedelta(minutes=330)
            w=(dt-datetime(2026,9,28)).days//7
            if w<0:
                continue
            u=users[r['customer_id']]
            cm=.22*(float(r['gmv'])-float(r['discount']))+float(r['delivery_fee'])-rates[dt.hour]-7
            if dt.hour<4:
                u[w]+=1
                u[10]+=float(r['gmv'])
                u[8]+=cm
            u[9]+=cm
        cls.groups=[[v for k,v in users.items() if arms[k]==a] for a in ('control','free_delivery')]
        cls.effects={r['metric']:r for r in report('effects')}

    def test_independent_inference(self):
        for metric,fn in [('orders',lambda v:sum(v[:8])),('night_cm',lambda v:v[8]),
                          ('all_cm',lambda v:v[9]),('late_minus_early',lambda v:sum(v[2:8])/6-sum(v[:2])/2)]:
            c,b=[[fn(u) for u in group] for group in self.groups]
            a1,a2=statistics.variance(c)/len(c),statistics.variance(b)/len(b)
            se=math.sqrt(a1+a2)
            df=(a1+a2)**2/(a1*a1/(len(c)-1)+a2*a2/(len(b)-1))
            d=statistics.mean(b)-statistics.mean(c)
            width=t.ppf(.975,df)*se
            r=self.effects[metric]
            for k,z in [('difference',d),('low95',d-width),('high95',d+width)]:
                self.assertAlmostEqual(float(r[k]),z,places=7)
            self.assertTrue(math.isclose(float(r['p']),2*t.sf(abs(d/se),df),rel_tol=1e-7))
    def test_weeks(self):
        for j,r in enumerate(report('weekly')):
            for g,k in zip(self.groups,['control','free']):
                self.assertEqual(sum(u[j] for u in g),int(r[k+'_orders']))
                self.assertAlmostEqual(statistics.mean(u[j] for u in g),float(r['control' if k=='control' else 'free_delivery']))
            self.assertGreaterEqual(float(r['holm_p']),float(r['p']))
    def test_denominator(self):
        for g,r in zip(self.groups,report('arms')):
            self.assertEqual(len(g),int(r['assigned']))
            self.assertEqual(sum(sum(v[:8])==0 for v in g),int(r['zero_night']))
            self.assertEqual(int(r['zero_night'])+int(r['buyers']),len(g))
    def test_clustered_aov(self):
        from scipy.stats import norm
        r=self.effects['aov']
        variance=0
        for arm,group in zip(['control','free_delivery'],self.groups):
            n=[sum(u[:8]) for u in group]
            g=[u[10] for u in group]
            avg=sum(g)/sum(n)
            self.assertAlmostEqual(avg,float(r[arm]),places=6)
            variance+=(statistics.variance(g)+avg**2*statistics.variance(n)-2*avg*statistics.covariance(g,n))/(len(n)*statistics.mean(n)**2)
        d=float(r['free_delivery'])-float(r['control'])
        self.assertAlmostEqual(float(r['difference']),d,places=6)
        for name,sign in [('low95',-1),('high95',1)]:
            self.assertAlmostEqual(float(r[name]),d+sign*norm.ppf(.975)*math.sqrt(variance),places=6)
        self.assertAlmostEqual(float(r['p']),2*norm.sf(abs(d)/math.sqrt(variance)),places=6)

    def test_bridge(self):
        d=lambda k:float(self.effects[k]['difference'])
        self.assertAlmostEqual(d('merchandise')+d('fees')-d('fulfillment'),d('night_cm'))
        self.assertAlmostEqual(d('night_cm')+d('day_cm'),d('all_cm'))
if __name__=='__main__':
    unittest.main()
