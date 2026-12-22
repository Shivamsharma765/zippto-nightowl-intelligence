import duckdb,csv,runpy
from pathlib import Path
db=duckdb.connect()
setup,*blocks=Path('scripts/answers.sql').read_text().split('-- Q')
db.execute(setup)
results=[]
for block in blocks:
    title,query=block.strip().split('\n',1)
    r=db.execute(query)
    results.append((title,query,[c[0] for c in r.description],r.fetchall()))
    print(title,results[-1][-1])
runpy.run_path('tests/verify_answers.py')['verify'](results)
notes=[
'Count one row per delivered order, including refunded deliveries. Use the full 16 weeks.',
'Subtract positive refund amounts from original GMV. Rank by the resulting city totals. Attribute refunds to placement time.',
'Divide night deliveries by all deliveries since launch, including both bands.',
'Use gross GMV before discounts and refunds. Each delivery has equal weight.',
'Equality counts as on time. Compare actual and promised minutes on each delivery.',
'Use 22% of (GMV less discount) plus fees less rider and packaging costs. Subtract the entire enabled-store calendar once, including idle nights. Refund liability is unspecified. See the Phase 2 sensitivity analysis.',
'Rank unrounded city contribution per night delivery. Total loss answers a different question.',
'Count distinct buyers after grouping by customer. Two deliveries on the same night qualify.',
'Divide total refunded rupees by gross GMV. Counting refunded orders would measure frequency.',
'The audit verified normalized copies agree. Keep the refund suffix so a legitimate refund remains a distinct event.',
'Count raw Z suffixes before deduplication or exclusions. The source-system check independently agrees.',
'Start with all assigned users and count matched order IDs. Keeping the night filter in the join preserves zeros. Lift uses unrounded group means relative to control. Statistical inference belongs to Phase 4.'
]
def fmt(k,v):
    if v is None:
        return 'baseline'
    if k.endswith('_pct'):
        return f'{v:.2f}%'
    if k=='orders_per_user':
        return f'{v:.6f}'
    if k in ('net_gmv','gross','refunded','aov','cm_per_order'):
        return f'{v:,.2f}'
    return f'{v:,}' if isinstance(v,int) else str(v)
doc=['# Zippto Night Owl | 12 verified business answers',
     'All amounts are INR. Night covers 00:00 inclusive to 04:00 exclusive IST. Q02 through Q09 and Q12 use placements from 28 September through 22 November 2026. Q01 covers all 16 weeks. Q10 and Q11 use raw events.',
     'Run the shared setup once in DuckDB from the project root. Each section pairs the result with its executed SQL. The [CSV](answers.csv) includes the setup in each query that requires it.',
     '## Shared setup','```sql\n'+setup.strip()+'\n```']
with Path('reports/answers.csv').open('w',newline='',encoding='utf8') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['id','question','answer','method','duckdb_sql'])
    for i,(title,query,cols,rows) in enumerate(results,1):
        key,question=title.split(' | ')
        formatted=[[fmt(k,v) for k,v in zip(cols,row)] for row in rows]
        answer=' / '.join(', '.join(k+'='+v for k,v in zip(cols,row)) for row in formatted)
        statement=(setup if i not in (1,10,11) else '')+query
        writer.writerow(['Q'+key,question,answer,notes[i-1],statement])
        if db.execute(statement).fetchall()!=rows:
            raise ValueError(key)
        table=[cols,['---']*len(cols),*formatted]
        doc.extend(['## Q'+key+' | '+question,
                    '\n'.join('| '+' | '.join(row)+' |' for row in table),
                    notes[i-1],'```sql\n'+query+'\n```'])
Path('reports/answers.md').write_text('\n\n'.join(doc)+'\n',encoding='utf8')
