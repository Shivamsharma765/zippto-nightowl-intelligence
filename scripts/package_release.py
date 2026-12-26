"""Assemble the public Streamlit app from approved aggregate inputs."""
import csv
from pathlib import Path

def number(s):
    try:
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return s

bonus={}
for key in ('daytime/profiles','daytime/weekly','daytime/comparisons','forecast/history',
            'forecast/outlook','forecast/models','forecast/cities'):
    with open('reports/'+key+'.csv',encoding='utf-8-sig') as f:
        bonus[key.split('/')[1]]=[{k:number(v) for k,v in row.items()} for row in csv.DictReader(f)]
d=Path('dashboard')
head,anchor,body=(d/'chat_app.py').read_text(encoding='utf-8-sig').rpartition('\nwith st.sidebar:')
for old,new in [
    ('["Ask the data","Unit economics","Store explorer","Fee experiment"]',
     '["Unit economics","Store explorer","Fee experiment","Daytime behaviour","Demand forecast","Ask the data"]'),
    ('    if page=="Ask the data":\n        pass',
     '    if page in ("Daytime behaviour","Demand forecast","Ask the data"):\n        st.caption("Independent analysis · Operations filters do not apply")'),
    ('\nif page=="Ask the data":', '''
    st.markdown("[Methods and evidence](https://github.com/Shivamsharma765/zippto-nightowl-intelligence)")
if page=="Daytime behaviour":
    daytime_view()
    st.stop()
if page=="Demand forecast":
    forecast_view()
    st.stop()
if page=="Ask the data":''')]:
    assert body.count(old)==1
    body=body.replace(old,new)
import base64, json, zlib
import runpy
segments=runpy.run_path('scripts/segments.py')['segments']
payload=base64.b64encode(zlib.compress(json.dumps(segments(),separators=(',',':')).encode(),9)).decode()
head+="\nsegment_blob="+repr(payload)+"\n"+(d/'segments.py.in').read_text(encoding='utf8')+"\n"
body=body.replace('["Night","Day"],horizontal=True)', '["Night","Day"],horizontal=True,key="delivery_choice",on_change=sync_window)')
body=body.replace('        start,end=st.slider', '        subset,band,window,arm=segment_filter(subset)\n        start,end=st.slider')
body=body.replace('This store has no night service. Choose Day or a night-enabled store.', 'No deliveries in this selection. Orders 0 · Total GMV ₹0.00 · Repeat rate and per-order metrics unavailable.')
body=body.replace('n=int(s.orders.sum())','twice,buyers=repeat_pair(city,loc,window,arm,start,end)\nn=int(s.orders.sum())')
body=body.replace('{scope.upper()}', '{scope.upper()} / {window} / {arm}')
body=body.replace('if page=="Unit economics":','''metrics([("Total GMV",rupee(s.gross.sum())),("Repeat rate",f"{100*twice/buyers:.2f}%")])
st.caption(f"{twice:,} of {buyers:,} distinct buyers placed at least two deliveries within this selection. Store-nights describe service coverage across both arms.")
if page=="Unit economics":''')
body=body.replace('"AOV","On time %","Refund %","nights"', '"AOV","gross","On time %","Refund %","nights"')
release=head+'\nbonus='+repr(bonus)+'\n'+(d/'bonus.py.in').read_text(encoding='utf-8-sig')+anchor+body
# Keep the earlier standalone builds unchanged. Theme the integrated release.
for old,new in {
    '#142941':'#f6f5f5','#00796B':'#CDCBCA','#C34636':'#ff365c',
    '#435BC4':'#ff849c','#E3E9F0':'#323232','#f2f5fa':'#101010',
    '#30465e':'#CDCBCA','#dce4ee':'#303030','background:white':'background:#151515',
    '#10273e':'linear-gradient(115deg,#171717 55%,#380812)','#72dfcb':'#ff5275',
    '#d1e0ef':'#CDCBCA','#00796b':'#ff476a','paper_bgcolor="white",plot_bgcolor="white"':
    'paper_bgcolor="#080808",plot_bgcolor="#080808"',
    'hoverlabel=dict(bgcolor=ink':'hoverlabel=dict(bgcolor="#242424"',
    'rgba(67,91,196,.14)':'rgba(255,23,73,.17)',
    '</style>':"""
[data-testid="stMetric"]{transition:border-color .2s}
[data-testid="stMetric"]:hover{border-color:#ff1749}
@media(max-width:640px){
.block-container{padding:3.6rem 1rem 2rem}
.hero{padding:18px}
[data-testid="stHorizontalBlock"]>[data-testid="stColumn"]:has([data-testid="stMetric"]){flex-basis:140px!important}
}
</style>"""
}.items():
    release=release.replace(old,new)
compile(release,'release.py','exec')
(d/'release.py').write_text(release,encoding='utf8')
