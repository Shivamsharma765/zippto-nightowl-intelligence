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
     '    if page in ("Daytime behaviour","Demand forecast","Ask the data"):\n        st.caption("Independent analysis ? Operations filters do not apply")'),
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
release=head+'\nbonus='+repr(bonus)+'\n'+(d/'bonus.py.in').read_text(encoding='utf-8-sig')+anchor+body
compile(release,'release.py','exec')
(d/'release.py').write_text(release,encoding='utf8')
