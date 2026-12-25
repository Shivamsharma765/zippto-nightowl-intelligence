"""Phase 8. From repository root, run python scripts/daytime.py after scripts/build.py."""
from pathlib import Path
import csv
import duckdb
import numpy as np
from scipy import stats

out=Path('reports/daytime')
out.mkdir(parents=True,exist_ok=True)
db=duckdb.connect()
db.execute(Path('scripts/daytime.sql').read_text())
def require(ok,name):
    if not ok:
        raise ValueError(name)
require(db.execute('select count(*),count(distinct customer_id),sum(day_orders),sum(night_orders),sum(pre_orders) from people').fetchone()==(42000,42000,144383,29343,143255),'population')
require(db.execute("select count(*) from orders where t not between -56 and 55 or (t<0 and band='Night')").fetchone()==(0,),'calendar')
require(db.execute("select sum(idle_cost) from 'data/processed/nights.parquet'").fetchone()[0]==0,'Idle costs require a separate unallocated expense row.')
for table in ['profiles','mix','transitions','weekly']:
    db.execute(f"copy (from {table}) to '{out}/{table}.csv' (header)")
q=db.execute("""select * exclude(first_night),coalesce(first_night<28,false) as early
 from people order by customer_id""").fetchnumpy()
require(all(not np.ma.getmaskarray(v).any() for v in q.values()),'unexpected missing data')
x={k:np.asarray(v) for k,v in q.items()}
for k in x:
    if x[k].dtype.kind not in 'OU':
        x[k]=x[k].astype(float)
night=x['night_orders']>0
treat=x['arm']=='free_delivery'
early=x['early']>0
x['day_active']=(x['day_orders']>0).astype(float)
x['retained']=x['day_active']
x['pre_active']=(x['pre_orders']>0).astype(float)
x['change_orders']=x['day_orders']-x['pre_orders']
x['change_gmv']=x['day_gmv']-x['pre_gmv']
x['change_cm']=x['day_cm']-x['pre_cm']
x['prior_trend']=x['pre_last']-x['pre_first']
x['prior_spend_trend']=2*x['prior4_gmv']-x['pre_gmv']
x['future_delta']=x['post_last']-x['pre_last']
x['future_gmv_delta']=x['last4_gmv']-x['prior4_gmv']
x['policy_cm']=x['day_cm']+x['night_variable']
x['total_delta']=x['total_orders']-x['pre_orders']
rows=[]
def compare(name,mask,keys,eligible=None):
    if eligible is None:
        eligible=np.ones(len(mask),dtype=bool)
    for k in keys.split():
        a,b=x[k][mask&eligible],x[k][~mask&eligible]
        test=stats.ttest_ind(a,b,equal_var=False)
        low,high=test.confidence_interval(.95)
        rows.append([name,k,len(a),len(b),a.mean(),b.mean(),a.mean()-b.mean(),low,high,test.pvalue])
compare('night_minus_no_night',night,'pre_orders pre_gmv day_active day_orders shopping_days day_gmv day_net day_checkout day_cm total_orders total_gmv total_cm reversed_cm full_cm change_orders change_gmv change_cm prior_trend prior_spend_trend total_delta')
compare('prior_buyers',night,'retained day_orders day_gmv change_orders change_gmv',x['pre_orders']>0)
compare('active_day_buyers',night,'day_orders day_gmv day_cm total_cm',x['day_orders']>0)
compare('early_minus_other',early,'post_last last4_gmv future_delta future_gmv_delta')
compare('free_minus_control',treat,'night_orders day_orders day_gmv day_net day_checkout day_cm policy_cm')
def save(name,columns,records):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(records)
save('comparisons','contrast metric n_left n_right left_mean right_mean difference low95 high95 p_nominal',rows)
# Pooled linear adjustment. All controls precede launch except randomized offer assignment at launch.
cities=sorted(set(x['city']))
base=np.column_stack([x['tenure'],x['pre_active'],x['pre_orders'],x['pre_gmv'],treat]+[x['city']==k for k in cities[1:]])
base=(base-base.mean(0))/base.std(0)
design=np.column_stack([np.ones(len(night)),night,base])
pinv=np.linalg.pinv(design)
hat=np.sum(design*pinv.T,axis=1)
adjusted=[]
for k in ['day_orders','day_gmv','day_net','day_cm','total_cm']:
    beta=pinv@x[k]
    se=np.linalg.norm(pinv[1]*(x[k]-design@beta)/(1-hat))
    half=stats.norm.ppf(.975)*se
    adjusted.append([k,beta[1],se,beta[1]-half,beta[1]+half,2*stats.norm.sf(abs(beta[1]/se))])
save('adjusted','metric adjusted_gap hc3_se low95 high95 p_nominal',adjusted)
with open('reports/experiment/effects.csv') as f:
    experiment={r['metric']:float(r['difference']) for r in csv.DictReader(f)}
for r in rows:
    k={'policy_cm':'all_cm','night_orders':'orders'}.get(r[1],r[1])
    if r[0]=='free_minus_control' and k in experiment:
        require(abs(experiment[k]-r[6])<1e-7,'Phase 4 agreement '+k)
print('Daytime tables ready')

