"""Cross-check all 12 results using raw CSV, Decimal and the Phase 2 cost controls."""
import csv
from collections import Counter,defaultdict
from decimal import Decimal as D
from datetime import datetime,timedelta

def read(name):
    with open('data/raw/'+name+'.csv',newline='') as f:
        yield from csv.DictReader(f)

def verify(results):
    def check(i,expected):
        actual=results[i-1][3]
        if actual!=expected:
            raise ValueError((i,actual,expected))
    stores={r['store_id']:r['city'] for r in read('stores')}
    enabled=Counter(r['city'] for r in read('stores') if r['night_enabled']=='True')
    rates={int(r['hour']):D(r['rider_cost_per_order']) for r in read('cost_rider_by_hour')}
    arms={r['customer_id']:r['experiment_group'] for r in read('experiment_assignment')}
    refunds={r['order_id'][:-2]:-D(r['gmv']) for r in read('orders') if r['status']=='REFUNDED'}
    seen=set()
    utc=extra=all_delivered=0
    buyers=Counter()
    totals=defaultdict(Counter)
    city_net=Counter()
    city_n=Counter()
    night_cm=Counter()
    for r in read('orders'):
        key=r['order_id']
        utc+=r['source_system']=='legacy_pos'
        if key in seen:
            extra+=1
            continue
        seen.add(key)
        if r['status']!='DELIVERED' or r['is_test']=='True':
            continue
        all_delivered+=1
        t=datetime.fromisoformat(r['created_at'].rstrip('Z'))
        if r['source_system']=='legacy_pos':
            t+=timedelta(minutes=330)
        if t<datetime(2026,9,28):
            continue
        city=stores[r['store_id']]
        g=D(r['gmv'])
        refund=refunds.get(key,0)
        city_net[city]+=g-refund
        band='Night' if t.hour<4 else 'Day'
        a=totals[band]
        a['n']+=1
        a['on']+=float(r['delivered_minutes'])<=int(r['promised_minutes'])
        a['gross']+=g
        a['ref']+=refund
        var=D('.22')*(g-D(r['discount']))+D(r['delivery_fee'])-rates[t.hour]-7
        a['cm']+=var
        if band=='Night':
            buyers[r['customer_id']]+=1
            city_n[city]+=1
            night_cm[city]+=var
    day,night=totals['Day'],totals['Night']
    for city,n in enabled.items():
        night_cm[city]-=2300*56*n
        night['cm']-=2300*56*n
    def pct(n,d):
        return round(100*float(n)/float(d),2)
    check(1,[(all_delivered,)])
    check(2,[(i,k,v) for i,(k,v) in enumerate(city_net.most_common(),1)])
    total=day['n']+night['n']
    check(3,[(night['n'],total,pct(night['n'],total))])
    pairs=sorted(totals.items())
    check(4,[(k,round(float(a['gross'])/a['n'],2)) for k,a in pairs])
    check(5,[(k,a['on'],a['n'],pct(a['on'],a['n'])) for k,a in pairs])
    check(6,[(k,a['n'],round(float(a['cm'])/a['n'],2)) for k,a in pairs])
    worst=min(night_cm,key=lambda k:night_cm[k]/city_n[k])
    check(7,[(worst,city_n[worst],round(float(night_cm[worst])/city_n[worst],2))])
    repeat=sum(n>=2 for n in buyers.values())
    check(8,[(repeat,len(buyers),pct(repeat,len(buyers)))])
    check(9,[(k,a['ref'],a['gross'],pct(a['ref'],a['gross'])) for k,a in pairs])
    check(10,[(extra,)])
    check(11,[(utc,)])
    users=Counter(arms.values())
    zero=Counter(g for u,g in arms.items() if not buyers[u])
    orders=Counter()
    for u,n in buyers.items():
        orders[arms[u]]+=n
    avg={g:orders[g]/users[g] for g in users}
    lift=round(100*(avg['free_delivery']-avg['control'])/avg['control'],2)
    check(12,[(g,users[g],zero[g],orders[g],round(avg[g],6),
               lift if g=='free_delivery' else None) for g in sorted(users)])
    print('All 12 questions matched the independent raw CSV calculation.')
