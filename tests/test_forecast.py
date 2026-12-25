"""Verify from raw CSV and independent arithmetic, without importing the forecaster."""
import csv, unittest, math, statistics
from collections import Counter
from datetime import date,datetime,timedelta
from decimal import Decimal as D

def rows(file):
    with open(file+'.csv',newline='') as f:
        yield from csv.DictReader(f)
def report(name):
    return list(rows('reports/forecast/'+name))

class Forecast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.anchor=date(2026,9,28)
        cls.out=report('outlook')
        cls.total=cls.out[-1]
        arm={r['customer_id']:r['experiment_group'] for r in rows('data/raw/experiment_assignment')}
        seen=set()
        cls.daily=Counter()
        cls.margin=Counter()
        cls.count=Counter()
        for r in rows('data/raw/orders'):
            key=r['order_id']
            if key in seen or r['status']!='DELIVERED' or r['is_test']=='True':
                continue
            seen.add(key)
            dt=datetime.fromisoformat(r['created_at'].rstrip('Z'))
            if r['source_system']=='legacy_pos':
                dt+=timedelta(minutes=330)
            if dt.hour>=4:
                continue
            cls.daily[dt.date()]+=1
            if dt.date()>=date(2026,10,26):
                cm=D('.22')*(D(r['gmv'])-D(r['discount']))+D(r['delivery_fee'])-65
                for group in ['All',arm[r['customer_id']]]:
                    cls.margin[group]+=cm
                    cls.count[group]+=1
        cls.y=[sum(cls.daily[cls.anchor+timedelta(days=7*w+d)] for d in range(7)) for w in range(8)]

    def test_calendar(self):
        self.assertEqual(len(self.daily),56)
        self.assertEqual(self.y,[int(r['orders']) for r in report('history')])
        self.assertEqual(sum(self.y),29343)
        for i,r in enumerate(self.out[:-1]):
            self.assertEqual(date.fromisoformat(r['start']),date(2026,11,23)+timedelta(weeks=i))
            self.assertEqual(date.fromisoformat(r['end']),date(2026,11,29)+timedelta(weeks=i))
            self.assertEqual(int(r['orders']),self.y[-1])

    def test_every_backtest(self):
        errors={}
        for r in report('backtest'):
            k=(date.fromisoformat(r['train_through'])-self.anchor).days//7+1
            h=int(r['horizon'])
            self.assertTrue(3<=k<8 and 1<=h<=min(4,8-k))
            train=self.y[:k]
            slope,intercept=statistics.linear_regression(range(k),train)
            ses=train[-1]/2
            for i in range(2,k):
                ses+=train[-i]/2**i
            ses+=train[0]/2**(k-1)
            f={'Last week':train[-1],'Two-week mean':statistics.mean(train[-2:]),
               'Expanding mean':statistics.mean(train),'SES 0.5':ses,
               'Linear trend':intercept+slope*(k+h-1)}[r['model']]
            self.assertAlmostEqual(f,float(r['forecast']))
            a=self.y[k+h-1]
            self.assertEqual(a,float(r['actual']))
            errors.setdefault((r['model'],h),[]).append(abs(f-a))
        for m in report('models'):
            es=[errors[m['model'],h] for h in range(1,5)]
            self.assertEqual(list(map(len,es)),[5,4,3,2])
            self.assertAlmostEqual(statistics.mean(map(statistics.mean,es)),float(m['balanced_mae']))
        self.assertEqual(report('models')[0]['model'],'Last week')

    def test_intervals(self):
        variance=sum((a-b)**2 for a,b in zip(self.y,self.y[1:]))/7
        for r,factor in zip(self.out,[1,2,3,4,30]):
            for level,crit in [('80',1.41492392765),('95',2.36462425159)]:
                half=crit*math.sqrt(factor*variance)
                self.assertEqual(int(r['low'+level]),math.floor(int(r['orders'])-half))
                self.assertEqual(int(r['high'+level]),math.ceil(int(r['orders'])+half))
        self.assertEqual(len(report('coverage')),16)

    def test_costs(self):
        unit=self.margin['All']/self.count['All']
        self.assertAlmostEqual(float(self.total['unit_cm']),float(unit))
        self.assertEqual(float(self.total['fixed_cost']),16*28*2300)
        self.assertEqual(int(self.total['orders']),4*self.y[-1])
        self.assertAlmostEqual(float(self.total['cm']),float(unit*4*self.y[-1]-1030400))
        self.assertEqual(int(self.total['break_even_orders']),math.ceil(1030400/unit))
        for r in report('scenarios'):
            self.assertAlmostEqual(float(r['contribution']),float(r['orders'])*float(r['unit_cm'])-1030400)
        paid=report('scenarios')[-1]
        self.assertEqual(int(paid['orders']),round(self.count['control']*42000/20902))
        self.assertAlmostEqual(float(paid['unit_cm']),float(self.margin['control']/self.count['control']))

    def test_city_reconciliation(self):
        c=report('cities')
        self.assertEqual(len(c),4)
        for k,v in [('projected_orders','orders'),('fixed_cost','fixed_cost'),('contribution','cm')]:
            self.assertAlmostEqual(sum(float(r[k]) for r in c),float(self.total[v]))

if __name__=='__main__':
    unittest.main(verbosity=2)
