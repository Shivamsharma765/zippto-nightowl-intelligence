# Zippto Night Owl | AccioJob India AI Open

[Open the six-view dashboard](https://zippto-night-owl-765.noisybrass256.chatgpt.site/) · [Source and history](https://github.com/Shivamsharma765/zippto-nightowl-intelligence) · [CFO memo](reports/Zippto_CFO_memo.pdf) · [Walkthrough](docs/final_walkthrough.md)

**Keep the ₹25 night fee and pause expansion.** Across 29,343 night deliveries from 28 September to 22 November 2026, contribution before night overhead was ₹1,429,286.57. The stores cost ₹2,060,800 to keep open. The resulting loss was ₹631,513.43. Confirm how much staffing cost can actually be avoided before closing stores.

## Evidence against the supplied rubric

|Area|Available marks|What to inspect|
|---|---:|---|
|M1 Data quality|12|[Audit](docs/audit.md), [counts](reports/flow.csv), [SQL checks](scripts/checks.sql) and [cleaning](scripts/economics.sql)|
|M2 Economics|18|[Definitions and refund alternatives](docs/economics.md), [unit bridge](reports/unit_bridge.csv)|
|M3 Business questions|20|[Twelve answers](reports/answers.md), [SQL](scripts/answers.sql), [checks](tests/verify_answers.py)|
|M4 Experiment|20|[Assignment, balance, intervals, novelty and incremental contribution](docs/experiment.md), [effects](reports/experiment/effects.csv)|
|M5 Interactive dashboard|12|[Public app](https://zippto-night-owl-765.noisybrass256.chatgpt.site/), [source](dashboard/release.py), [navigation test](tests/test_release.py)|
|M6 CFO decision|10|[One-page PDF](reports/Zippto_CFO_memo.pdf), [recommendation rationale](docs/cfo_walkthrough.md)|
|M7 AI accountability|8|[Disclosure](docs/AI_USAGE.md), [corrections](docs/verification.md), [history](docs/development_history.md), [release checks](reports/release_evidence.txt)|
|Bonus features|30 combined|[Daytime behaviour](docs/daytime.md), [forecast](docs/forecast.md), [Ask the data](docs/chat.md) and [example conversations](reports/chat_examples.md)|

These are available marks, not a score. The chatbot uses local TF-IDF retrieval, predefined computations and evidence from validated results. An explicit generative-model requirement would need separate work. Check competition-specific portal instructions for any additional delivery constraints.

The public app runs Streamlit in the browser using stlite. Allow time for the initial Python runtime download. For a local fallback, install requirements.txt and run `python -m streamlit run dashboard/release.py`. The snapshot works without row-level data. No redistribution permission was established for the source ZIP. Use an authorized copy for a full rebuild.
