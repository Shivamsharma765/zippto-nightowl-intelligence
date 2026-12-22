"""Reproduce the denominator mistake without changing the production pipeline."""
import duckdb

def replay():
    con=duckdb.connect()
    rows=con.execute("""
    WITH deliveries AS (
      SELECT customer_id, since_launch AND band='Night' AS nt
      FROM 'data/processed/economics.parquet'
    ), counts AS (
      SELECT experiment_group, customer_id, countif(nt) AS raw_count
      FROM 'data/raw/experiment_assignment.csv'
      LEFT JOIN deliveries USING(customer_id) GROUP BY ALL
    )
    SELECT experiment_group, count(*), count(raw_count), count(*)-count(raw_count),
           countif(coalesce(raw_count,0)=0), sum(raw_count),
           avg(raw_count), avg(coalesce(raw_count,0))
    FROM counts GROUP BY experiment_group ORDER BY experiment_group
    """).fetchall()
    con.close()
    if [r[:6] for r in rows]!=[('control',20902,20026,876,16476,13589),
                               ('free_delivery',21098,20308,790,16556,15754)]:
        raise ValueError(rows)
    print('Arm | assigned | non-null | omitted | all zero-night | orders | flawed mean | fixed mean')
    for r in rows:
        print(' | '.join(map(str,r[:6])),f'| {r[6]:.8f} | {r[7]:.8f}')
    for k in [6,7]:
        print(('Flawed' if k==6 else 'Fixed')+f' lift = {100*(rows[1][k]/rows[0][k]-1):.6f}%')

if __name__=='__main__':
    replay()
