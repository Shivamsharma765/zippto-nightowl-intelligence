"""Offline report built from the forecast tables, with a local scenario calculator."""
from pathlib import Path
import csv,json
from datetime import date
from html import escape
out=Path('reports/forecast')
def read(name):
    with (out/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
hist=read('history')
forecast=read('outlook')
total=forecast[-1]
def amount(v):
    return ('−' if float(v)<0 else '')+'₹'+format(abs(float(v)),',.0f')
def table(header,rows):
    return '<div class="wrap"><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(c))+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
s="""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Night Owl | Four-week demand</title>
<style>
*{box-sizing:border-box}body{font:16px/1.55 system-ui,sans-serif;background:#f1f5f8;color:#172d42;max-width:1000px;margin:auto;padding:2vw}
section,header{background:white;margin:16px 0;padding:clamp(16px,3vw,32px);border-radius:16px}header{background:#10273e;color:white}
small{letter-spacing:1.8px;color:#81e5cd}h1,h2{line-height:1.17;margin:10px 0}h1{font-size:clamp(26px,4vw,40px)}
p{max-width:85ch}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;white-space:nowrap}
th,td{border-bottom:1px solid #e1e8ed;padding:9px;text-align:right}th,summary{color:#007368}td:first-child,th:first-child{text-align:left}
.wrap{overflow:auto}svg{min-width:660px;width:100%;font-size:13px}label{display:block;font-weight:600}input{width:100%;accent-color:#047e71}
#result{font-weight:650;font-size:1.3rem;background:#edf6f6;border-radius:9px;padding:14px}
button{background:#142f48;color:white;border:none;padding:10px 20px;border-radius:8px;cursor:pointer}summary{cursor:pointer;font-weight:bold}
@media print{section{break-inside:avoid}body{font-size:12px}}
</style><header><small>ZIPPTO　 /　 NIGHT OWL　 •　 FOUR-WEEK OUTLOOK</small>
<h1>14,152 night deliveries would leave a ₹3.33 lakh contribution loss</h1>
<p>23 November – 20 December 2026 · Forecast as of 22 November · Four cities · 16 enabled stores</p>
<p>Budget for 3,538 deliveries a week at the recent mix of fees and baskets. At that margin, even the upper 95% demand estimate falls below break-even.</p></header>
<section><h2>Weekly night deliveries</h2><p>Dark line shows actuals. Teal shows the forecast. The darker band covers the model’s 80% prediction interval and the lighter band covers 95%. Week labels show Mondays in IST.</p>
<div class="wrap"><svg viewBox="0 0 900 325" role="img" aria-label="Eight observed weeks followed by a level forecast at 3,538 orders with widening prediction intervals">"""
def X(i):return 60+i*73
def Y(n):return 270-(float(n)-2800)*.155
def points(seq):return ' '.join(f'{X(i)},{Y(n):.2f}' for i,n in seq)
for tick in range(3000,4201,300):
    s+=f'<path d="M55 {Y(tick)}H880" stroke="#dae2ea"/><text x="6" y="{Y(tick)+4}">{tick:,}</text>'
for level,color in [('95','#d7eeeb'),('80','#96d3ca')]:
    coords=[(7,hist[-1]['orders'])]+[(i+8,r['high'+level]) for i,r in enumerate(forecast[:-1])]+list(reversed([(i+8,r['low'+level]) for i,r in enumerate(forecast[:-1])]))
    s+=f'<polygon points="{points(coords)}" fill="{color}"/>'
rows=hist+forecast[:-1]
for start,stop,color in [(0,8,'#142f48'),(7,12,'#007368')]:
    coords=points((i,rows[i]['orders']) for i in range(start,stop))
    s+=f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/>'
for i,r in enumerate(rows):
    n=r['orders']
    label=date.fromisoformat(r.get('week_start',r.get('start'))).strftime('%d %b')
    color='#142f48' if i<8 else '#007368'
    s+=f'<circle cx="{X(i)}" cy="{Y(n)}" r="5" fill="{color}"><title>{label} · {n}</title></circle><text text-anchor="middle" x="{X(i)}" y="294">{label}</text><text text-anchor="middle" x="{X(i)}" y="{Y(n)-13}" fill="{color}">{n}</text>'
s+='</svg></div>'
s+=table('Week starting|Deliveries|80% range|95% range|Contribution',[(date.fromisoformat(r['start']).strftime('%d %b') if r['week']!='Total' else 'Four weeks',f"{int(r['orders']):,}",r['low80']+'–'+r['high80'],r['low95']+'–'+r['high95'],amount(r['cm'])) for r in forecast])
s+="""<p>Four-week intervals account for common weekly shocks. Holding contribution per delivery constant, the 95% demand range implies losses of ₹2.55–4.10 lakh. Fee, cost and mix changes could move actual results outside this range.</p></section>
<section><h2>What would close the gap?</h2><p>Change demand and contribution before store costs independently. The fixed bill is ₹10,30,400. This is a sensitivity exercise. The two sliders do not estimate how a fee change affects demand.</p>
<label>Four-week deliveries <output id="v"></output><input id="orders" type="range" min="10000" max="25000" value="14152" step="1"></label>
<label>Contribution per order before stores <output id="u"></output><input type="range" id="margin" min="30" max="90" value="49.30167680672269" step="any"></label>
<p id="result" aria-live="polite"></p><button id="reset">Reset to forecast</button>
<script>
const el=id=>document.getElementById(id),rs=n=>n.toLocaleString('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:2});
function recalc(){const v=+el('orders').value,u=+el('margin').value;el('v').textContent=v.toLocaleString('en-IN');el('u').textContent=rs(u);
el('result').textContent='Contribution '+rs(v*u-1030400)+' · Break-even at '+Math.ceil(1030400/u).toLocaleString('en-IN')+' orders'}
document.querySelectorAll('input').forEach(i=>i.oninput=recalc);el('reset').onclick=()=>{document.querySelectorAll('input').forEach(i=>i.value=i.defaultValue);recalc()};recalc()
</script>"""
s+=table('Scenario|Orders|Unit margin|Contribution',[(r['scenario'],f"{int(r['orders']):,}",f"₹{float(r['unit_cm']):.2f}",amount(r['contribution'])) for r in read('scenarios')])
s+='<p>The paid case scales recent control-arm orders to all assigned users. It assumes comparable customers, prices and capacity. It is a policy scenario, with no guarantee of a stable response.</p></section><section><h2>City planning allocation</h2>'
s+=table('City|Orders|Store expense|Contribution',[(r['city'],f"{int(r['projected_orders']):,}",amount(r['fixed_cost']),amount(r['contribution'])) for r in read('cities')])
s+='<p>City counts split network volume using the last four weeks of demand. These are planning allocations, without separate city backtests.</p></section><section><h2>How the forecast was selected</h2>'
s+=table('Model|Balanced MAE|Pooled MAE|RMSE|WAPE|Next four weeks',[(r['model'],*[f'{float(r[k]):.2f}' for k in ['balanced_mae','pooled_mae','rmse']],f"{float(r['wape_pct']):.2f}%",f"{float(r['next_four_total']):,.0f}") for r in read('models')])
s+='<p>Average the absolute errors separately at each lead time, then give the four lead times equal weight. Last week had the smallest balanced error. Only two overlapping windows cover the full forecast horizon.</p>'
s+=table('Cutoff|Forecast|Observed|Absolute error %',[(r['train_through'],int(float(r['forecast'])),int(float(r['actual'])),f"{float(r['ape_pct']):.2f}%") for r in read('full_windows') if r['model']=='Last week'])
s+='<p>Source · Zippto v1.1 delivered orders between midnight and 04:00 IST. Only eight weeks were available. Prediction intervals use a driftless random walk with independent normal weekly changes and an estimated scale. Refit after each observed week.</p></section></html>'
(out/'forecast.html').write_text(s,encoding='utf8')
