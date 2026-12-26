# Zippto Night Owl | AccioJob India AI Open

[Hosted Streamlit dashboard](https://zippto-nightowl-intelligence.vercel.app/streamlit.html) · All six views, filters, drill-downs and Plotly charts.<br>
[Fast Vercel dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html) · Same validated results with no Python startup.<br>
**[Report link · Complete seven-page PDF](reports/Zippto_Full_Report.pdf)** · CFO memo, 12 answers with SQL, data quality, experiment and AI judgment.

[Open the six-view dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html) · [Source and history](https://github.com/Shivamsharma765/zippto-nightowl-intelligence) · [CFO memo](reports/Zippto_CFO_memo.pdf) · [Walkthrough](docs/final_walkthrough.md)

**Keep the ₹25 night fee and pause expansion.** Across 29,343 night deliveries from 28 September to 22 November 2026, contribution before night overhead was ₹1,429,286.57. The stores cost ₹2,060,800 to keep open. The resulting loss was ₹631,513.43. Confirm how much staffing cost can actually be avoided before closing stores.

## Evidence against the supplied rubric

|Area|Available marks|What to inspect|
|---|---:|---|
|M1 Data quality|12|[Audit](docs/audit.md), [counts](reports/flow.csv), [SQL checks](scripts/checks.sql) and [cleaning](scripts/economics.sql)|
|M2 Economics|18|[Definitions and refund alternatives](docs/economics.md), [unit bridge](reports/unit_bridge.csv)|
|M3 Business questions|20|[Twelve answers](reports/answers.md), [SQL](scripts/answers.sql), [checks](tests/verify_answers.py)|
|M4 Experiment|20|[Assignment, balance, intervals, novelty and incremental contribution](docs/experiment.md), [effects](reports/experiment/effects.csv)|
|M5 Interactive dashboard|12|[Public app](https://zippto-nightowl-intelligence.vercel.app/explore.html), [fast client](dashboard/views.js), [Vercel checks](reports/vercel_check.txt), [Streamlit reference](dashboard/release.py)|
|M6 CFO decision|10|[One-page PDF](reports/Zippto_CFO_memo.pdf), [recommendation rationale](docs/cfo_walkthrough.md)|
|M7 AI accountability|8|[Disclosure](docs/AI_USAGE.md), [corrections](docs/verification.md), [history](docs/development_history.md), [release checks](reports/release_evidence.txt)|
|Bonus features|30 combined|[Daytime behaviour](docs/daytime.md), [forecast](docs/forecast.md), [Ask the data](docs/chat.md) and [example conversations](reports/chat_examples.md)|

These are available marks, not a score. The chatbot uses local TF-IDF retrieval, predefined computations and evidence from validated results. An explicit generative-model requirement would need separate work. Check competition-specific portal instructions for any additional delivery constraints.

## Verification against 100 core and 30 bonus marks

|Area|Verification and limits|
|---|---|
|M1|All nine source files matched the supplied ZIP. Six audit tests cover the snapshot. Retain the anomaly and exclusion trail.|
|M2|Five economics tests passed. Compare 30 geography, delivery window and refund combinations with validated totals. Refund funding remains an assumption.|
|M3|All 12 SQL results matched independent raw CSV calculations.|
|M4|Four tests and the denominator replay passed. Show the baseline imbalance, assignment uncertainty, intervals and direct fading test.|
|M5|Both dashboards include GMV, repeat rates, hour bands and group filters. All 45 filter checks matched DuckDB. The four public files matched the local build. The live six-view check included a city and store drill-down, refund changes, phone layout, chatbot evidence and Plotly expansion.|
|M6|The rebuilt PDF has one page, matching text and a verified Vercel link. It covers all four cities, fee policy and financial risks.|
|M7|The AI log records implementation, mistakes and repairs. Git contains development history. Automated checks do not establish personal review.|
|Daytime|Five tests passed. Report spending, order frequency, overall contribution and the uncertainty around displacement. Cohorts were self-selected.|
|Forecast|Five tests passed. Compare five models and show both prediction levels and fixed-cost sensitivity. Only two overlapping full backtest windows were available.|
|Chat|Seven Python tests and 449 browser logic prompt checks passed, plus suggestions and follow-ups. The chatbot uses retrieval and scoped arithmetic. Confirm whether the portal requires a generative model.|

The [clean rebuild](reports/release_evidence.txt) passed 34 Python tests including one integrated journey, additional dashboard smoke checks and 53 output comparisons. Prompt and scenario checks are separate from that test count. See the [performance evidence](reports/vercel_check.txt) for network measurements.

## Delivery

Use the [Vercel overview](https://zippto-nightowl-intelligence.vercel.app/) or [six-view dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html). The [Streamlit reference](https://zippto-nightowl-intelligence.vercel.app/streamlit.html) also remains available. The submission ZIP includes the four built files in dist. See [README](README.md) for local use and rebuild instructions. The original source ZIP and row-level tables are excluded because no redistribution grant was established.
