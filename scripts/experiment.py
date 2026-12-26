"""Run after build.py from the project root. No customer data exported."""
import csv
from pathlib import Path
import duckdb
import numpy as np
from scipy import stats

db=duckdb.connect()
db.execute(Path('scripts/experiment.sql').read_text())
def check(condition,label):
    if not condition:
        raise ValueError(label)
def one(sql):
    return db.execute(sql).fetchone()
check(one("""select count(*),count(distinct a.customer_id),count(distinct c.customer_id),
 countif(assigned_at=date '2026-09-28' and signup_date<=assigned_at)
 from a full join c using(customer_id)""")== (42000,42000,42000,42000),'assignment')
check(one("""select count(*) from e left join a using(customer_id) where
 e.experiment_group is distinct from a.experiment_group or
 (band='Night' and (not since_launch or delivery_fee is distinct from
 if(a.experiment_group='control',25,0)))""")== (0,),'exposure')
x=db.execute('from u order by customer_id').fetchnumpy()
for k,v in x.items():
    check(not np.ma.getmaskarray(v).any(),k)
    x[k]=np.asarray(v)
T=x['arm']=='free_delivery'
nt,nc=int(T.sum()),int((~T).sum())
check((nt,nc)==(21098,20902) and set(x['arm'])=={'control','free_delivery'},'arms')
x['buyer']=x['orders']>0
x['pre_active']=x['pre_orders']>0
x['all_cm']=x['night_cm']+x['day_cm']
x['merchandise']=.22*(x['gmv']-x['discounts'])
x['fulfillment']=65*x['orders']
check(np.allclose(x['merchandise']+x['fees']-x['fulfillment'],x['night_cm'],rtol=0,atol=1e-8),'bridge')
for scope,refund in [('night',x['refunds']),('all',x['refunds']+x['day_refunds'])]:
    for name,share in [('reverse',.22),('full',1)]:
        x[scope+'_'+name]=x[scope+'_cm']-share*refund
weeks=np.column_stack([x[f'w{i}'] for i in range(1,9)]).astype(float)
check(np.array_equal(weeks.sum(1),x['orders']),'weekly')
check([(int(x['orders'][m].sum()),int(x['buyer'][m].sum())) for m in (~T,T)]==
      [(13589,4426),(15754,4542)],'Q12')
for m in (~T,T):
    check(np.isclose(x['night_cm'][m].sum(),586968.5802 if m is T else 842317.9902,rtol=0,atol=.001),'CM')
check(np.isclose(x['orders'][T].mean()-x['orders'][~T].mean(),15754/21098-13589/20902),'ITT denominator')
check(sum(x['pre_orders'])==143255 and sum(x['day_orders'])==144383,'day counts')
out=Path('reports/experiment')
out.mkdir(exist_ok=True)
def save(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            w.writerow([format(v,'.11g') if isinstance(v,(np.floating,float)) else v for v in row])

def compare(key):
    v=x[key].astype(float)
    t,c=v[T],v[~T]
    test=stats.ttest_ind(t,c,equal_var=False)
    ci=test.confidence_interval(.95)
    return [key,c.mean(),t.mean(),t.mean()-c.mean(),ci.low,ci.high,test.pvalue]
def ratio(key):
    v=x[key].astype(float)
    t,c=v[T],v[~T]
    r=t.mean()/c.mean()
    se=np.sqrt(t.var(ddof=1)/nt/t.mean()**2+c.var(ddof=1)/nc/c.mean()**2)
    return [100*(r-1),*(100*(r*np.exp(np.array([-1,1])*stats.norm.ppf(.975)*se)-1))]
def holm(ps):
    order=np.argsort(ps)
    return np.minimum(1,np.maximum.accumulate(np.array(ps)[order]*np.arange(len(ps),0,-1)))[np.argsort(order)]

cities=sorted(set(x['city']))
counts=[]
for city in cities:
    x[city]=x['city']==city
    counts.append([sum(x[city][~T]),sum(x[city][T])])
srm=stats.chisquare([nc,nt])
citytest=stats.chi2_contingency(counts)
save('assignment','check statistic df p',[
 ['equal_allocation',srm.statistic,1,srm.pvalue],['city_by_arm',citytest.statistic,citytest.dof,citytest.pvalue]])
balance=[]
for k in ['tenure','pre_active','pre_orders','pre_gmv','pre_cm']+cities:
    v=x[k].astype(float)
    sd=np.sqrt((v[T].var(ddof=1)+v[~T].var(ddof=1))/2)
    row=compare(k)
    balance.append(row+[row[3]/sd])
header='metric control free_delivery difference low95 high95 p'
save('balance',header+' smd holm_p',[r+[p] for r,p in zip(balance,holm([r[6] for r in balance]))])
x['early']=weeks[:,:2].mean(1)
x['later']=weeks[:,2:].mean(1)
x['late_minus_early']=x['later']-x['early']
x['second_half_minus_first']=weeks[:,4:].mean(1)-weeks[:,:4].mean(1)
x['weekly_slope']=weeks@(np.arange(8)-3.5)/42
metrics='orders buyer gmv discounts refunds merchandise fees fulfillment night_cm night_reverse night_full day_orders day_cm all_cm all_reverse all_full early later late_minus_early second_half_minus_first weekly_slope'.split()
# Ratio of arm totals. Use customer-level influence scores for clustered orders.
def order_value(mask):
    orders=x['orders'][mask].astype(float)
    gross=x['gmv'][mask].astype(float)
    estimate=gross.sum()/orders.sum()
    influence=(gross-estimate*orders)/orders.mean()
    return estimate,influence.var(ddof=1)/len(orders)
avc,vc=order_value(~T)
avf,vf=order_value(T)
gap=avf-avc
avse=np.sqrt(vc+vf)
half=stats.norm.ppf(.975)*avse
aov_row=['aov',avc,avf,gap,gap-half,gap+half,2*stats.norm.sf(abs(gap/avse))]
save('effects',header,[compare(k) for k in metrics]+[aov_row])
keys=[f'w{i}' for i in range(1,9)]
weekly=[compare(k) for k in keys]
save('weekly',header+' holm_p lift_pct low_pct high_pct control_orders free_orders',
 [r+[p]+ratio(k)+[int(x[k][~T].sum()),int(x[k][T].sum())] for k,r,p in zip(keys,weekly,holm([r[-1] for r in weekly]))])
save('lift','period lift_pct low95_pct high95_pct',[[k]+ratio(k) for k in ['orders','early','later']])
save('arms','group assigned zero_night buyers orders fees variable_cm',[
 [name,int(m.sum()),int((~x['buyer'][m]).sum()),int(x['buyer'][m].sum()),int(x['orders'][m].sum()),
 x['fees'][m].sum(),x['night_cm'][m].sum()] for name,m in [('control',~T),('free_delivery',T)]])
# Resample entire customers within each arm, retaining correlations across outcomes and weeks.
rng=np.random.default_rng(20261222)
features=['orders','night_cm','all_cm','late_minus_early']
matrix=np.column_stack([x[k] for k in features])
def bootstrap(data):
    draws=[]
    for _ in range(100):
        ids=rng.integers(len(data),size=(50,len(data)),dtype=np.int32)
        draws.append(np.column_stack([np.take(col,ids).mean(1) for col in data.T.copy()]))
    return np.vstack(draws)
bt,bc=bootstrap(matrix[T]),bootstrap(matrix[~T])
delta=np.column_stack([bt-bc,100*(bt[:,0]/bc[:,0]-1)])
save('bootstrap','metric low95 high95',[[k,*np.percentile(col,[2.5,97.5])] for k,col in zip(features+['lift_pct'],delta.T)])
print('Assignment, fee, weekly, Q12 and contribution checks passed.')
# Center baseline-only features and fit separate slopes by arm. HC3 inference.
z=np.column_stack([x[k] for k in ['tenure','pre_active','pre_orders','pre_gmv','pre_cm']+cities[1:]])
z=(z-z.mean(0))/z.std(0)
design=np.column_stack([np.ones(len(T)),T,z,z*T[:,None]])
pinv=np.linalg.pinv(design)
hat=(design*pinv.T).sum(1)
def adjusted(k):
    y=x[k].astype(float)
    beta=pinv@y
    residual=y-design@beta
    se=np.linalg.norm(pinv[1]*residual/(1-hat))
    diff=beta[1]
    return [k,diff,se,diff-1.959964*se,diff+1.959964*se,2*stats.norm.sf(abs(diff/se))]
save('adjusted','outcome difference hc3_se low95 high95 p',
     [adjusted(k) for k in features+['buyer','day_cm']])
save('scaled','outcome treated_n estimated_change low95 high95',
 [[k,nt,*[v*nt for v in compare(k)[3:6]]] for k in ['orders','night_cm','day_cm','all_cm']])
