# Zippto Night Owl | Are late-night orders profitable?

[Live dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html) · [Submission and rubric](SUBMISSION.md) · [CFO memo](reports/Zippto_CFO_memo.pdf) · [Walkthrough](docs/final_walkthrough.md) · [Test evidence](reports/release_evidence.txt)

Night deliveries lost ₹21.52 per order after store costs. Keep the ₹25 fee and pause expansion. Explore the unit economics, individual stores, fee experiment, daytime behaviour, demand forecast and evidence-backed chat in one app.

## Review the project

1. Read the [one-page CFO report](reports/Zippto_CFO_memo.pdf) and the [12 business answers](reports/answers.md).
2. Open the [Vercel overview](https://zippto-nightowl-intelligence.vercel.app/) or go straight to [all six views](https://zippto-nightowl-intelligence.vercel.app/explore.html). Switch refund treatment, drill into a store and export the filtered CSV. Explore the fee experiment, daytime behaviour and forecast. Ask Q6 in chat to inspect verified SQL.
3. See the [130-mark evidence map](SUBMISSION.md), [AI disclosure](docs/AI_USAGE.md) and [walkthrough questions](docs/walkthrough.md).

## Why the dashboard opens faster

The default route renders interactive SVG charts, filters and local TF-IDF chat from 352 validated store-week aggregates and precomputed reports. There is no Python runtime download on this route. Expand loads Plotly for zoom and PNG export. The [original Streamlit dashboard](https://zippto-nightowl-intelligence.vercel.app/streamlit.html) remains available for comparison.

|Vercel page|Compressed response, last transfer|Median of three downloads|
|---|---:|---:|
|Overview|5,738 bytes|0.167 s|
|Six views|42,883 bytes|0.351 s|

[Public checks and raw timings](reports/vercel_check.txt) cover HTTP transfers. They exclude browser rendering and later Plotly downloads. Network and cache conditions vary.

## Release verification

33 Python tests passed. All 12 SQL answers matched independent calculations and all 52 rebuilt outputs matched. The fast client passed 449 prompt checks plus suggestions, follow-ups and 30 contribution comparisons. See [recorded results](reports/release_evidence.txt).

## Reproduce the dashboard

From a clone or extracted ZIP, use Node 22 to build the public files from the included snapshot. No source archive is needed for this step.

```powershell
node dashboard/build.mjs
python -m http.server 8000 --directory dist
```

Open http://localhost:8000/explore.html. The ZIP also contains the built dist folder. The original Streamlit client runs with `python -m streamlit run dashboard/release.py` after installing the dependencies.

## Verify from source

Use Python 3.13, Node 22 and a Git clone for commit metadata and Windows with Segoe UI for the memo. The [original v1.1 archive](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) and row-level tables are excluded. The [business questions](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797841249760-zippto_12_questions.txt) are answered in [SQL](scripts/answers.sql).

```powershell
python -m pip install -r requirements.txt
node dashboard/build.mjs
python -X utf8 scripts/verify_release.py "C:\path\to\1797833337810-zippto_night_owl_v1.1.zip"
```

The [verifier](scripts/verify_release.py) uses a temporary folder and refreshes [release evidence](reports/release_evidence.txt). It checks the analytical pipeline, the Streamlit reference, the JavaScript parity tests and the Vercel build. When the source changes, regenerate dashboard/release.py first, then run `python scripts/package_fast.py` and `node dashboard/build.mjs`. A hash check rejects a stale snapshot. Only aggregate data is published.
