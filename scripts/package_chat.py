"""Build a single-file Streamlit release with an aggregate-only evidence catalogue."""
import csv,json,hashlib,runpy,re,base64
from pathlib import Path
from html import escape
d=Path('dashboard')
engine=(d/'assistant_engine.py').read_text(encoding='utf-8-sig')
norm=runpy.run_path(str(d/'assistant_engine.py'))['norm']
def read(file):
    with Path('reports',file+'.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def index(file,key):
    return {r[key]:r for r in read(file)}
qa=index('answers','id')
assert list(qa)==[f'Q{i:02}' for i in range(1,13)]
lookup={}
def register(line,k):
    lookup[hashlib.sha256(norm(line).encode()).hexdigest()]=k
for line in Path('data/raw/questions.md').read_text(encoding='utf8').splitlines():
    m=re.match(r'^(\d+)\. (.*)',line)
    if m:
        k=f'Q{int(m[1]):02}'
        for value in [line,m[2],qa[k]['question']]:register(value,k)
assert set(lookup.values())==set(qa)
effects=index('experiment/effects','metric')
arms=index('experiment/arms','group')
lift=index('experiment/lift','period')
profiles=index('daytime/profiles','label')
change=next(r for r in read('daytime/comparisons') if r['contrast']=='night_minus_no_night' and r['metric']=='change_orders')
f=read('forecast/outlook')[-1]
def diff(key):
    return float(effects[key]['difference'])
def value(g,k):return float(profiles[g][k])
def interval(r,digits=2):
    return f"{float(r['low95']):.{digits}f} to {float(r['high95']):.{digits}f}"
special={}
def add(k,answer,evidence,source,scope='Network · 28 Sep – 22 Nov 2026 IST',kind='Analysis'):
    special[k]=dict(answer=answer,evidence=evidence,source=source,scope=scope,kind=kind)
c,t=arms['control'],arms['free_delivery']
r=lift['orders']
add('lift',f"Free delivery raised observed night orders per assigned user by {float(r['lift_pct']):.2f}% (95% interval {float(r['low95_pct']):.2f}% to {float(r['high95_pct']):.2f}%).\nNight contribution changed by ₹{diff('night_cm'):.2f} per assigned user and combined contribution by ₹{diff('all_cm'):.2f}.",
    f"Free {t['orders']} / {t['assigned']} versus control {c['orders']} / {c['assigned']}. Divide the first rate by the second and subtract one. All assignments including zero buyers. Welch p = {float(effects['orders']['p']):.3g}. Shared capacity held fixed. Assignment generation is undocumented.",
    'reports/experiment/arms.csv, lift.csv and effects.csv')
add('novelty',f"Night order lift fell from {float(lift['early']['lift_pct']):.2f}% in weeks 1–2 to {float(lift['later']['lift_pct']):.2f}% in weeks 3–8.",
    f"Difference in weekly changes {diff('late_minus_early'):.4f} orders per user. Exploratory split. Fading does not establish its cause.",'reports/experiment/lift.csv and effects.csv')
add('cohort',f"{int(profiles['Night']['users']):,} night buyers, including {int(profiles['Night']['day_buyers']):,} daytime buyers.\nDaytime GMV per customer was ₹{value('Night','spend'):,.2f} for night buyers versus ₹{value('No night','spend'):,.2f} for others.\nDay orders per person were {value('Night','frequency'):.3f} versus {value('No night','frequency'):.3f}. Combined contribution averaged ₹{value('Night','combined_unit'):.2f} versus ₹{value('No night','combined_unit'):.2f}.",
    f"{profiles['Night']['users']} night buyers vs {profiles['No night']['users']} others, including inactive customers. Post-launch cohorts are self-selected. Contribution includes store allocations.",'reports/daytime/profiles.csv')
add('shift',f"No clear evidence of daytime displacement. Relative change {float(change['difference']):.3f} daytime orders per customer (95% interval {interval(change,3)}).",
    'Eight-week after-minus-before changes for night buyers minus others. Both had access to night service. This comparison cannot establish causality.','reports/daytime/comparisons.csv · change_orders')
add('forecast',f"Expected {int(f['orders']):,} night deliveries (95% prediction interval {int(f['low95']):,}–{int(f['high95']):,}).\nProjected contribution ₹{float(f['cm']):,.2f}. Break-even requires {int(f['break_even_orders']):,} orders.",
    f"Last observed week × 4. Only two complete overlapping four-week backtests. Recent unit contribution ₹{float(f['unit_cm']):.2f} before ₹{float(f['fixed_cost']):,.0f} fixed cost. Unchanged mix assumed. No actuals supplied.",'reports/forecast/outlook.csv and models.csv','Network · 23 Nov – 20 Dec 2026 IST','Forecast')
bundle={'lookup':lookup,'qa':qa,'special':special}
app=(d/'app.py').read_text(encoding='utf8')
anchor='with st.sidebar:'
head,body=app.split(anchor,1)
body=body.replace('["Unit economics","Store explorer","Fee experiment"]','["Ask the data","Unit economics","Store explorer","Fee experiment"]').replace('    if page!="Fee experiment":','    if page=="Ask the data":\n        pass\n    elif page!="Fee experiment":').replace('\nif page=="Fee experiment":','\nif page=="Ask the data":\n    chat_page()\nif page=="Fee experiment":')
release=head+engine+'\nBOOK='+repr(bundle)+'\n'+(d/'chat_view.py.in').read_text(encoding='utf-8-sig')+'\n'+anchor+body
compile(release,'chat_app.py','exec')
(d/'chat_app.py').write_text(release,encoding='utf8')
page=(d/'index.html').read_text(encoding='utf-8-sig')
page=page.replace("const src=await (await fetch('./app.py')).text();","const src=new TextDecoder().decode(Uint8Array.from(atob('"+base64.b64encode(release.encode()).decode()+"'),c=>c.charCodeAt(0)));")
page=page.replace('Night delivery lost ₹21.52 per order.','Ask the Zippto data').replace('<a href="./app.py" download>Download Streamlit source</a>','<span>Aggregate results only · No external AI API</span>')
(d/'Ask_Zippto.html').write_text(page,encoding='utf8')
print('Built portable chatbot with',len(qa),'SQL results and',len(special),'analysis summaries')
