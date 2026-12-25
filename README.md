# Zippto Night Owl | Analysis and decision memo

Start with the [quality audit and walkthrough](docs/audit.md). The [column catalogue](reports/schema.csv) lists types, null counts, distinct values and ranges. [Inventory](reports/inventory.csv) records source hashes, byte sizes and counts by first-column key. The [AI log](docs/verification.md) records checks and corrections.

## Reproduce from the repository root

Use Python 3.13 (tested on 3.13.9) and the pinned DuckDB wheel. On Windows use py instead of python if needed.

```powershell
python -m pip install -r requirements.txt
python scripts/audit.py "C:\path\to\1797833337810-zippto_night_owl_v1.1.zip"
python tests/test_audit.py
```

With data/raw already populated, omit the ZIP argument. Supplying the archive verifies existing files byte for byte and creates only missing files. Use the supplied flat v1.1 archive. A mismatch stops extraction. Run both commands after changes. The tests intentionally pin this snapshot. Investigate failures before refreshing baselines.

- [Source archive](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) was supplied locally. The separately downloaded [questions](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797841249760-zippto_12_questions.txt) matched questions.md by SHA-256.
- scripts/audit.py scans all rows and runs scripts/checks.sql in memory. reports/ contains aggregates. The schema catalogue uses text order for created_at because it preserves original timestamp syntax.
- data/private/ledger.parquet records one decision per input occurrence with raw and normalized times and cities. The pair order_id and rn identifies a copy within this run. Identical copies are interchangeable. data/private/review.csv lists refunds exceeding discounted goods value. Both are regenerated locally.
- No redistribution grant appears in the nine files or external question sheet. The linked repository was empty. Keep data/, archives and private extracts out of Git pending explicit permission. Review aggregate publication against competition terms before sharing. The dashboard was published separately via Sites. The GitHub write was rejected.

## Phase 2

Read the [unit economics walkthrough](docs/economics.md). After installing requirements, run python scripts/build.py with the ZIP path or existing data/raw. This includes Phase 1 and writes validated local Parquet files to data/processed. Summary and unit_bridge in reports cover the launch period. Use python tests/test_economics.py to verify them again.

## Phase 3

After the Phase 2 build, run python scripts/answers.py from the repository root. It executes [12 DuckDB queries](scripts/answers.sql), checks all results against [independent raw CSV calculations](tests/verify_answers.py), then creates the [walkthrough](reports/answers.md) and [answer table with standalone queries](reports/answers.csv). Q12 reports descriptive lift only.

## Phase 4

Read the [free delivery experiment walkthrough](docs/experiment.md). Install the updated requirements, run the Phase 2 build, then run python scripts/experiment.py and python tests/test_experiment.py from the repository root. Aggregate results are in reports/experiment. No assignment-level outputs are published.

## Phase 5

[Open Night Owl](https://zippto-night-owl-765.noisybrass256.chatgpt.site/) or read the [dashboard walkthrough](docs/dashboard.md). The portable app in dashboard/app.py needs only dashboard/requirements.txt. Rebuild from the validated local dataset using scripts/package_dashboard.py.

## Phase 6

[One-page CFO memo](reports/Zippto_CFO_memo.pdf) and [recommendation walkthrough](docs/cfo_walkthrough.md). Regenerate with scripts/cfo.py after building the economics and experiment reports. The walkthrough lists PDF dependencies.


## Phase 7

Read the [AI disclosure and error analysis](docs/AI_USAGE.md), [development history](docs/development_history.md), [verification evidence](reports/m7_evidence.txt) and [36 walkthrough questions](docs/walkthrough.md). The quick demo runs with python tests/replay_denominator.py after Phase 2. See the disclosure for the full isolated rebuild.

## Phase 8 | Daytime behaviour

[Read the analysis and walkthrough](docs/daytime.md) or open the generated reports/daytime/daytime.html offline. Run python scripts/daytime.py, python tests/test_daytime.py and python scripts/daytime_report.py after Phase 4. The report uses Plotly from dashboard/requirements.txt. Only aggregates leave the in-memory customer table.

## Phase 9 | Four-week forecast

[Walkthrough and backtests](docs/forecast.md) ? [Offline report](reports/forecast/forecast.html) ? [Forecast table](reports/forecast/outlook.csv). After Phase 2 run python scripts/forecast.py, python tests/test_forecast.py and python scripts/forecast_report.py.

## Phase 10 | Ask the data

[Chat walkthrough](docs/chat.md) · [Example replies](reports/chat_examples.md) · [Portable browser edition](dashboard/Ask_Zippto.html). Run python -m streamlit run dashboard/chat_app.py with dashboard/requirements.txt installed. This is the local chatbot release. The public dashboard still uses the earlier build.
