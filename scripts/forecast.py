"""Four-week forecast from the last observed Sunday. Run in repository root."""
import csv,json,math
from datetime import date,timedelta
from pathlib import Path
import numpy as np
from scipy.stats import t
import duckdb

out=Path('reports/forecast')
def save(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)

def candidates(train):
    x=np.asarray(train,dtype=float)
    level=x[0]
    for obs in x[1:]:
        level=.5*obs+.5*level
    line=np.polyfit(np.arange(len(x)),x,1)
    return {'Last week':np.repeat(x[-1],4),'Two-week mean':np.repeat(x[-2:].mean(),4),
            'Expanding mean':np.repeat(x.mean(),4),'SES 0.5':np.repeat(level,4),
            'Linear trend':np.maximum(0,np.polyval(line,len(x)+np.arange(4)))}

def bounds(train,forecast,steps):
    # No-drift weekly random walk. Scale estimated about zero from observed weekly differences.
    delta=np.diff(train)
    scale=np.sqrt(np.mean(delta**2))
    variance_factor=steps if steps else sum(i*i for i in range(1,5))
    return [max(0,forecast+scale*math.sqrt(variance_factor)*t.ppf(q,df=len(delta)))
            for q in [.025,.10,.90,.975]]

def window(base,h):
    start=base+timedelta(days=1+7*(h-1))
    return start,start+timedelta(days=6)

def run():
    out.mkdir(exist_ok=True,parents=True)
    db=duckdb.connect()
    db.execute(Path('scripts/forecast.sql').read_text())
    for name in ['daily','history']:
        db.execute(f"copy (from {name} order by 1) to '{out}/{name}.csv' (header)")
    y=np.asarray([r[0] for r in db.sql('select orders from history order by wk').fetchall()],float)
    base=db.sql('select max(dt) from daily').fetchone()[0]
    if len(y)!=8 or y.sum()!=29343 or db.sql('select count(distinct order_date) from n').fetchone()[0]!=56:
        raise ValueError('Check history completeness and update v1.1 cutoff')
    # Always feed a prefix, never a shuffled split. 14 paired forecast targets per model.
    errors={m:[] for m in candidates(y)}
    back=[]; totals=[]; calibration=[]
    for k in range(3,len(y)):
        cutoff=base-timedelta(weeks=len(y)-k)
        for model,preds in candidates(y[:k]).items():
            for h,pred in enumerate(preds[:len(y)-k],1):
                actual=y[k+h-1]
                err=pred-actual
                back.append([model,cutoff,h,window(cutoff,h)[0],actual,pred,err,abs(err)])
                errors[model].append((h,actual,err))
                if model=='Last week':
                    lo,l,u,hi=bounds(y[:k],pred,h)
                    calibration.append([cutoff,h,actual,lo,l,u,hi,int(l<=actual<=u),int(lo<=actual<=hi)])
            if len(y)-k>=4:
                actual=y[k:k+4].sum()
                totals.append([model,cutoff,actual,preds.sum(),preds.sum()-actual,
                               100*abs(preds.sum()-actual)/actual])
                if model=='Last week':
                    lo,l,u,hi=bounds(y[:k],preds.sum(),0)
                    calibration.append([cutoff,'Total',actual,lo,l,u,hi,int(l<=actual<=u),int(lo<=actual<=hi)])
    save('backtest','model train_through horizon week_start actual forecast bias_orders absolute_error',back)
    save('full_windows','model train_through actual forecast error ape_pct',totals)
    save('coverage','train_through horizon actual low95 low80 high80 high95 inside80 inside95',calibration)
    scores=[]
    for m,v in errors.items():
        h,a,e=np.array(v).T
        mae=[np.mean(abs(e[h==j])) for j in range(1,5)]
        scores.append([m,np.mean(mae),np.mean(abs(e)),np.sqrt(np.mean(e**2)),
                       100*sum(abs(e))/sum(a),np.mean(e),*mae,sum(candidates(y)[m])])
    scores.sort(key=lambda r:r[1])
    save('models','model balanced_mae pooled_mae rmse wape_pct bias h1_mae h2_mae h3_mae h4_mae next_four_total',scores)
    if scores[0][0]!='Last week':
        raise ValueError('Revisit interval assumptions for new winner')
    level=int(y[-1])
    unit,refund,fee=db.sql('select avg(variable_cm),avg(refund_amount),avg(delivery_fee) from recent').fetchone()
    stores=db.sql("select count(*) from 'data/raw/stores.csv' where night_enabled").fetchone()[0]
    rate=json.loads(Path('data/raw/cost_sheet.json').read_text())['night_store_cost_per_store_per_night_inr']
    fixed=rate*stores*7
    rows=[]
    for h in [1,2,3,4,0]:
        n=level if h else level*4
        cost=fixed if h else fixed*4
        start,end=window(base,h) if h else (window(base,1)[0],window(base,4)[1])
        pi=[int(fn(v)) for fn,v in zip([math.floor]*2+[math.ceil]*2,bounds(y,n,h))]
        rows.append([h or 'Total',start,end,n,*pi,unit,cost,n*unit-cost,
                     *[v*unit-cost for v in pi],math.ceil(cost/unit)])
    save('outlook','week start end orders low95 low80 high80 high95 unit_cm fixed_cost cm cm_low95 cm_low80 cm_high80 cm_high95 break_even_orders',rows)
    scenarios=[]
    def scenario(title,count,margin):
        scenarios.append([title,count,margin,fixed*4,count*margin-fixed*4,math.ceil(fixed*4/margin)])
    for title,m in [('Base',unit),('Reverse 22% of refunds',unit-.22*refund),('Full refund expense',unit-refund),
                    ('Rider cost up INR 5',unit-5),('Rider cost down INR 5',unit+5)]:
        scenario(title,level*4,m)
    for title,multiple in [('Volume down 10%',.9),('Volume up 10%',1.1)]:
        scenario(title,round(level*4*multiple),unit)
    # A policy scenario based on observed paid-arm orders per assigned user, not a forecast of switching.
    arm_n,arm_unit=db.sql("select count(*),avg(variable_cm) from recent where experiment_group='control'").fetchone()
    assigned,paid=db.sql("select count(*),countif(experiment_group='control') from 'data/raw/experiment_assignment.csv'").fetchone()
    scenario('Paid arm recent rate scaled to roster',round(arm_n*assigned/paid),arm_unit)
    save('scenarios','scenario orders unit_cm fixed_cost contribution break_even_orders',scenarios)
    # Largest remainder allocation. City margins use local recent mix, then a common reconciliation offset.
    source=db.sql("""with c as (select city,count(*) stores from 'data/raw/stores.csv'
          where night_enabled group by city)
          select city,count(*) orders,avg(variable_cm),stores from recent join c using(city)
          group by city,stores order by city""").fetchall()
    shares=np.array([r[1] for r in source],float)
    shares/=shares.sum()
    exact=shares*level*4
    counts=np.floor(exact).astype(int)
    counts[np.argsort(-(exact-counts))[:level*4-counts.sum()]]+=1
    margins=np.array([r[2] for r in source])
    offset=unit-np.average(margins,weights=counts)
    city=[]
    for (name,volume,m,ns),count,share in zip(source,counts,shares):
        city.append([name,volume,share,count,m,m+offset,ns*rate*28,count*(m+offset)-ns*rate*28])
    save('cities','city recent_orders weight projected_orders raw_unit reconciled_unit fixed_cost contribution',city)
    print('Recent unit CM, refund, fee, paid-arm volume, weekly RMS change',unit,refund,fee,arm_n,np.sqrt(np.mean(np.diff(y)**2)))
if __name__=='__main__':
    run()
