"""Rebuild the audit, validate v1.1, then publish local Phase 2 tables."""
import runpy
import subprocess
import sys
from pathlib import Path

ctx = runpy.run_path('scripts/audit.py')
subprocess.run([sys.executable,'tests/test_audit.py'],check=True)
db, cost = ctx['db'], ctx['cost']
db.execute("""create table rates as select ?::decimal(5,2) margin_rate,
 ?::decimal(10,2) packaging, ?::decimal(10,2) fixed_cost""",
 [cost['gross_margin_on_goods'],cost['packaging_cost_per_order'],
  cost['night_store_cost_per_store_per_night_inr']])
db.execute(Path('scripts/economics.sql').read_text())
stage=Path('data/staging')
stage.mkdir(parents=True,exist_ok=True)
for table,key in [('clean','order_id'),('economics','order_id'),('refunds','refund_id'),
                  ('nights','store_id,order_date')]:
    db.execute(f"copy (from {table} order by {key}) to '{stage}/{table}.parquet' (compression zstd)")
for table in ('summary','unit_bridge'):
    db.execute(f"copy (from {table} order by market,band) to '{stage}/{table}.csv' (header)")
subprocess.run([sys.executable,'tests/test_economics.py','--stage'],check=True)
processed=Path('data/processed')
processed.mkdir(exist_ok=True)
for name in ('clean.parquet','economics.parquet','nights.parquet','refunds.parquet',
             'summary.csv','unit_bridge.csv'):
    dest=processed if name.endswith('.parquet') else Path('reports')
    (stage/name).replace(dest/name)
print('Validated Phase 2 files published locally.')
