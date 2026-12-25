"""Create a self-contained chart report. No customer rows or external requests."""
from pathlib import Path
import csv
from datetime import date,timedelta
import plotly.graph_objects as go
from plotly.io import to_html
out=Path('reports/daytime')
def read(name):
    with (out/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
p={r['label']:r for r in read('profiles')}
w=read('weekly')
groups=['Night','No night']
def value(g,k):
    return float(p[g][k])
def table(labels,keys):
    s='<table><thead><tr><th>Per customer</th>'+''.join('<th>'+k+'</th>' for k in labels)+'</tr></thead><tbody>'
    for key,title,fmt in keys:
        s+='<tr><td>'+title+'</td>'+''.join('<td>'+fmt.format(value(g,key))+'</td>' for g in labels)+'</tr>'
    return s+'</tbody></table>'
colors=['#00756b','#475bb7']
fig=go.Figure()
for metric,title in [('frequency','Day orders'),('spend','Day GMV (₹)'),('contribution','Day contribution (₹)')]:
    for i,g in enumerate(groups):
        rows=[r for r in w if r['cohort']==g]
        fig.add_scatter(name=g+' cohort',x=[date(2026,8,3)+timedelta(days=7*(int(r['wk'])-1)) for r in rows],
          y=[float(r[metric]) for r in rows],mode='lines+markers',line=dict(color=colors[i],width=2.5,dash=['solid','dot'][i]),
          visible=metric=='frequency',hovertemplate='%{x|%d %b} · %{y:.3f}<extra>%{fullData.name}</extra>')
fig.add_shape(type='line',xref='x',x0='2026-09-28',x1='2026-09-28',yref='paper',y0=0,y1=1,line=dict(width=1,dash='dash',color='#778294'))
fig.add_annotation(x='2026-09-28',y=1.12,yref='paper',text='Launch · 28 Sep',showarrow=False)
fig.update_layout(template='plotly_white',height=400,font=dict(family='Arial',color='#142941'),margin=dict(t=95,b=45,l=45,r=16),
 xaxis=dict(tickformat='%d %b'),hovermode='x unified',legend=dict(orientation='h',y=-.18),
 updatemenus=[dict(x=0,y=1.33,xanchor='left',buttons=[dict(label=s,method='update',args=[{'visible':[j//2==i for j in range(6)]}])
 for i,s in enumerate(['Day orders','Day GMV (₹)','Day contribution (₹)'])])])
def render(fig,id,js=False):
    return to_html(fig,full_html=False,include_plotlyjs=js,div_id=id,config={'displayModeBar':False,'responsive':True})
bars=go.Figure()
for key,title,color in [('day_unit','Day contribution','#00756b'),('night_unit','Night contribution','#bb4934'),('combined_unit','Combined','#142941')]:
    y=[value(g,key) for g in groups]
    bars.add_bar(x=['Night buyers','No night orders'],y=y,name=title,marker_color=color,text=[f'₹{v:.2f}' for v in y],textposition='outside',cliponaxis=False)
bars.update_layout(template='plotly_white',height=350,margin=dict(t=36,b=30,l=50,r=15),legend=dict(orientation='h',y=-.16),yaxis=dict(tickprefix='₹'))
s="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zippto | Daytime behaviour</title><style>
body{font:16px/1.55 system-ui;color:#172d42;max-width:940px;margin:0 auto;padding:3vw;background:#f3f6fa}
header,section{background:white;padding:clamp(16px,3vw,36px);border-radius:16px;margin:14px 0}
header{background:#112c44;color:white}small{color:#8ce1d1;font-weight:bold;letter-spacing:2px}
h1,h2{line-height:1.17;margin:12px 0}h1{font-size:clamp(25px,4vw,40px)}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{padding:8px 4px;text-align:right;border-bottom:1px solid #e2e9ec}th{color:#00756b}td:first-child,th:first-child{text-align:left}
aside{overflow:auto}p{max-width:82ch}details{padding:12px 0}summary{cursor:pointer;font-weight:bold}
@media print{section{break-inside:avoid}body{background:white;font-size:12px}}
</style><header><small>ZIPPTO　/　NIGHT OWL　 •　 CUSTOMER ANALYSIS</small>
<h1>Night buyers spent about the same by day and contributed ₹70.64 less overall.</h1>
<p>28 September – 22 November 2026 · 42,000 customers · IST</p>
<p>8,968 customers ordered at night. Of those, 7,740 also ordered by day. The other 33,032 customers placed no night orders, including 4,420 with no orders at all.</p></header>
<section><h2>Daytime behaviour across 16 weeks</h2>
<p>Select a metric and hover over a week. Both lines use fixed groups defined by post-launch behaviour. Each point includes non-buyers. The scale changes with the metric.</p>"""
s+=render(fig,'weekly',True)
s+='<aside>'+table(groups,[('users','Customers','{:,.0f}'),('pre_frequency','Prior day orders','{:.3f}'),('frequency','Post-launch day orders','{:.3f}'),('spend','Day GMV','₹{:,.2f}'),('net_spend','After refunds','₹{:,.2f}'),('aov','GMV per day order','₹{:,.2f}'),('total_gmv','All-hours GMV','₹{:,.2f}')])+'</aside></section>'
s+='<section><h2>Where the contribution gap comes from</h2>'+render(bars,'margin')
s+="""
<p>Night buyers generated ₹29.94 lakh by day. Their ₹6.32 lakh allocated night loss left ₹23.63 lakh across both periods. This positive balance includes daytime demand that could exist without night service.</p>
<aside>"""+table(['Both','Day only','Night only','Inactive'],[('users','Customers','{:,.0f}'),('frequency','Day orders','{:.2f}'),('day_unit','Day CM','₹{:,.2f}'),('night_unit','Night CM','₹{:,.2f}'),('combined_unit','Total CM','₹{:,.2f}')])+"""</aside>
<p>CM means contribution after specified costs, including allocated night store expense. The baseline uses the supplied revenue formula. The gap remains negative under both refund alternatives.</p></section>
<section><h2>Did late orders replace daytime purchases?</h2>
<p><b>There is no clear evidence of substitution.</b> Day orders fell by 0.015 per night buyer and rose by 0.038 per comparison customer. The relative change was −0.053 orders per customer, with a 95% interval from −0.114 to +0.008. A modest decline remains plausible.</p>
<p>In the separate fee experiment, the free-delivery group placed 0.033 more daytime orders per assigned user (95% interval −0.026 to +0.091). Both arms could order at night. This tests the fee policy only.</p>
<details><summary>What would settle the question?</summary><p>Compare randomized night availability in matched service areas with unchanged daytime terms. Measure day demand, customer contribution, service failures and genuinely avoidable expenses across each catchment. Allow for orders moving between stores.</p></details>
<p><b>Decision</b> · Keep the ₹25 default fee. Do not count pre-existing daytime demand as a benefit of extending hours.</p></section></html>"""
(out/'daytime.html').write_text(s,encoding='utf8')

