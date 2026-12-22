"""Run from repository root. No writes to raw data."""
import csv, hashlib, json, zipfile, sys
from pathlib import Path
import duckdb

raw = Path('data/raw')
out = Path('reports')
out.mkdir(exist_ok=True)
def sha(b):
    return hashlib.sha256(b).hexdigest()

if len(sys.argv)>1:
    with zipfile.ZipFile(sys.argv[1]) as z:
        for name in z.namelist():
            if name != Path(name).name:
                raise ValueError(name)
            f = raw/name
            b = z.read(name)
            if not f.exists():
                raw.mkdir(parents=True,exist_ok=True)
                f.open('xb').write(b)
            if f.read_bytes()!=b:
                raise ValueError('Source mismatch '+name)

def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)

db=duckdb.connect()
sql=db.sql
sql("set threads=2")
files=[['filename','bytes','sha256','rows','distinct_keys']]
profile=[['table','column','type','nulls','distinct_present','minimum','maximum']]
for f in sorted(raw.iterdir()):
    rec=[f.name,f.stat().st_size,sha(f.read_bytes())]
    files.append(rec)
    if f.suffix!='.csv':
        rec.extend(['',''])
        continue
    t=f.stem
    types={'orders':dict(created_at='VARCHAR',gmv='DECIMAL(14,2)',discount='DECIMAL(14,2)',delivery_fee='DECIMAL(14,2)'),
           'cost_rider_by_hour':dict(rider_cost_per_order='DECIMAL(14,2)')}.get(t)
    opt=',types='+str(types) if types else ''
    sql(f"create table {t} as from read_csv('{f.as_posix()}',sample_size=-1{opt})")
    cols=sql(f'describe {t}').fetchall()
    rec.extend(sql(f'select count(*),count(distinct "{cols[0][0]}") from {t}').fetchone())
    for c,typ,*_ in cols:
        profile.append([t,c,typ,*sql(f'select count(*)-count("{c}"), count(distinct "{c}"),min("{c}"),max("{c}") from {t}').fetchone()])
save('inventory',files)
save('schema',profile)
cost=json.loads((raw/'cost_sheet.json').read_text())
if [cost[k] for k in ('gross_margin_on_goods','packaging_cost_per_order','night_store_cost_per_store_per_night_inr')]!=[.22,7,2300]:
    raise ValueError('Review changed costs')
for stmt in Path('scripts/checks.sql').read_text().split(';'):
    if stmt.strip():
        sql(stmt)
for name in ['anomalies','timing','flags','cities','flow','refund_checks','coverage','integrity','exceptions']:
    r=sql('from '+name+' order by all')
    save(name,[r.columns,*r.fetchall()])

# Keep record-level decisions private. rn identifies a copy, not the file line.
Path('data/private').mkdir(exist_ok=True)
sql("copy (from ledger order by order_id,rn) to 'data/private/ledger.parquet' (format parquet)")
sql("""copy (select r.order_id,d.order_id parent_id,d.gmv,d.discount,-r.gmv refund
 from x r join d on r.order_id=d.order_id||'-R'
 where r.rn=1 and -r.gmv>d.gmv-d.discount order by r.order_id)
 to 'data/private/review.csv' (header)""")
