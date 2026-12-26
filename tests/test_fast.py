"""Compare the fast client with the verified Python app without a browser."""
import ast, json, runpy, subprocess
from pathlib import Path

env=runpy.run_path('tests/test_chat.py')
cases=[]
tree=ast.parse(Path('tests/test_chat.py').read_text(encoding='utf8'))
for node in (item for fn in ast.walk(tree) if isinstance(fn,ast.FunctionDef) and fn.name in ('test_supported','test_rejections') for item in ast.walk(fn)):
    if isinstance(node,ast.For) and isinstance(node.iter,ast.List):
        for value in node.iter.elts:
            if isinstance(value,ast.Tuple) and all(isinstance(v,ast.Constant) for v in value.elts):
                cases.append(ast.literal_eval(value))
            elif isinstance(value,(ast.Constant,ast.BinOp)) and isinstance(node.target,ast.Name) and node.target.id=='q':
                cases.append([ast.literal_eval(value) if isinstance(value,ast.Constant) else 'x'*351,None])
for city in env['frame'].city.unique():
    for band in ('Night','Day'):
        for week in range(1,9):
            for metric in ('orders','net GMV','CM per order','AOV','refund rate','on time rate'):
                q=f'{city} {band} {metric} week {week}'
                cases.append([q,env['ask'](q)['answer'].split(' · ')[1]])
for k,v in env['book']['qa'].items():
    cases.append([k,v['answer'].replace(' / ','\n')])
# Independent buyer-level checks from validated orders and original assignment.
db=env['duckdb'].connect()
db.execute("""create table facts as
select city,'Store '||lpad(cast(dense_rank() over(partition by city order by store_id) as varchar),2,'0') as loc,
1+(order_date-date '2026-09-28')//7 as wk,order_hour as h,
case when a.experiment_group='control' then 'Control' else 'Free delivery' end as arm,
e.customer_id,gmv,cm_sheet from 'data/processed/economics.parquet' e
join 'data/raw/experiment_assignment.csv' a using(customer_id) where since_launch""")
checks=[]
for city,store,start,end in [('All cities','All stores',1,8),('Mumbai','All stores',2,6),('Hyderabad','Store 04',3,3)]:
    for hour,lo,hi in [('00–03',0,3),('04–05',4,5),('06–21',6,21),('22–23',22,23),('All',4,23)]:
        for arm in ['All groups','Control','Free delivery']:
            result=db.execute("""with buyers as (select customer_id,count(*) n,sum(gmv) g,sum(cm_sheet) c from facts
              where wk between ? and ? and h between ? and ? and (city=? or ?='All cities')
              and (loc=? or ?='All stores') and (arm=? or ?='All groups') group by customer_id)
              select coalesce(sum(n),0),coalesce(sum(g),0),coalesce(sum(c),0),coalesce(countif(n>1),0),count(*) from buyers""",
              [start,end,lo,hi,city,city,store,store,arm,arm]).fetchone()
            checks.append([dict(city=city,store=store,start=start,end=end,hour=hour,arm=arm,band='Night' if lo==0 else 'Day'),list(map(float,result))])
subprocess.run(['node','tests/fast.mjs'],input=json.dumps([cases,checks]),text=True,check=True)

landing = Path('dist/index.html').read_text(encoding='utf8')
assert '<section id="overview">' in landing and 'data-mode="overview" aria-pressed="true"' in landing
assert all(f'<section id="{mode}" hidden>' in landing for mode in ('analytics', 'python'))
print('Overview is the initial view. Dashboard and Streamlit start hidden.')
