# Zippto Night Owl | Are late-night orders profitable?

[Live dashboard](https://zippto-night-owl-765.noisybrass256.chatgpt.site/) · [Submission and rubric](SUBMISSION.md) · [CFO memo](reports/Zippto_CFO_memo.pdf) · [Walkthrough](docs/final_walkthrough.md) · [Test evidence](reports/release_evidence.txt)

Night deliveries lost ₹21.52 per order after store costs. Keep the ₹25 fee and pause expansion. Explore the unit economics, individual stores, fee experiment, daytime behaviour, demand forecast and evidence-backed chat in one app.

## Run the dashboard

Tested with Python 3.13.9 on Windows. Run from the repository root.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run dashboard/release.py
```

## Verify from source

Use a Git clone for commit metadata and Windows with Segoe UI for the memo. The [original v1.1 archive](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) and row-level tables are excluded. The [business questions](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797841249760-zippto_12_questions.txt) are answered in [SQL](scripts/answers.sql).

```powershell
python -X utf8 scripts/verify_release.py "C:\path\to\1797833337810-zippto_night_owl_v1.1.zip"
```

The verifier rebuilds in a temporary folder, checks all phases and refreshes reports/release_evidence.txt. To keep processed data locally, run scripts/build.py with the same ZIP argument. For release generation follow the command order in [the verifier](scripts/verify_release.py). The public Sites build serves dashboard/index.html with dashboard/release.py renamed to app.py. Earlier app.py and chat_app.py are intermediate builds. GitHub does not automatically deploy the site.

## Release checks

33 tests passed plus dashboard smoke checks, denominator replay and independent verification of 12 SQL results. All 47 regenerated outputs matched after text normalization or one-page PDF text comparison. Live browser checks confirmed 8,968 night buyers, ₹263.46 combined contribution per night buyer and 14,152 forecast orders in both planning and chat. The browser showed the evidence control. Cloudflare blocked a direct scripted download, so the hosted file was checked by behaviour. The staged source was compared locally.

See the [AI disclosure](docs/AI_USAGE.md) and [development history](docs/development_history.md). Earlier phase notes describe the state at that point in development.

## Fast Vercel dashboard

[Overview](https://zippto-nightowl-intelligence.vercel.app/) · [All six views](https://zippto-nightowl-intelligence.vercel.app/explore.html) · [Streamlit fallback](https://zippto-nightowl-intelligence.vercel.app/streamlit.html)

The Vercel build embeds the 352 public store-week aggregates, report summaries and verified question catalogue. JavaScript draws the initial SVG charts and runs local TF-IDF retrieval. Plotly loads on Expand for interactive zoom and export. No Python download is required on the default route. The original Python app remains the reference implementation.

After regenerating dashboard/release.py run these commands from the repository root using Python 3.13 and Node 22. The build refuses a stale snapshot. The parity tests compare the new client with Python and the validated summary.

```powershell
python -X utf8 scripts/package_fast.py
node dashboard/build.mjs
python -X utf8 tests/test_fast.py
```
