> Phase 11 update · [GitHub publication and live dashboard](../SUBMISSION.md) now include all bonuses. Older deployment notes are historical.

# Night Owl | Dashboard walkthrough

[Open the public dashboard](https://zippto-nightowl-intelligence.vercel.app/explore.html)

[Hosted Streamlit version](https://zippto-nightowl-intelligence.vercel.app/streamlit.html) · [Hour bands, group filters and repeat-rate definitions](final_walkthrough.md#7-defend-the-dashboard-filters)

## A two-minute demonstration

1. Start at **Unit economics** with all cities, night, weeks 1-8 and the cost-sheet treatment. The INR 48.71 contribution before store costs cannot cover INR 70.23 of store costs. The resulting loss of INR 21.52 per delivery reconciles to Phase 2. Hover over weekly points and the cost bars to trace it.
2. Switch to Day. Contribution rises to INR 97.17. Return to Night and change the refund policy. Reversing 22% of refunds gives INR 24.36 loss per order. Full liability gives INR 34.44 loss. The source leaves liability open. This sensitivity check shows the conclusion survives the choice.
3. Reset to Cost sheet. Rank the cities by CM / order and then Total CM. Hyderabad loses the most per order while Gurugram loses the most rupees in total. Select Hyderabad, then Store explorer, then Store 01. Narrow the week range. A single store shows weekly rows. Download CSV exports only the displayed summary.
4. Open Fee experiment. The group means include 33,032 non-buyers. Explain why lift of 14.85% coexists with a night contribution decline of INR 12.48 per assigned customer. Point to the week 8 interval spanning zero. The formal decay test and model assumptions are in [Phase 4](experiment.md).

## Current Vercel client

The default client computes filters locally in JavaScript. Use From week and Through week to narrow dates. Expand opens Plotly on demand. Download CSV exports the filtered breakdown. The [transfer checks](../reports/vercel_check.txt) cover the public files.

## Original Streamlit implementation and historical deployment

|Choice|Why it matters|
|---|---|
|Streamlit controls and Plotly charts|Python manages one set of filters. Hover details show precise values without putting every number on every chart. The narrative changes with the selection.|
|Post-launch period only|All eight weeks offer night service. A pre-launch comparison would confuse unavailable service with low demand. Week 1 begins 28 September 2026 and week 8 ends 22 November IST.|
|Location and time hierarchy|A city selection reveals local store numbers. Store numbers are display aliases within each city. A store without night service shows an explicit message. Only eligible stores appear at night.|
|Weekly store summaries|DuckDB compresses 173,726 post-launch deliveries into 352 city, store, week and band combinations. The smallest contains 128 deliveries. No event records or customer, rider or original store identifiers are shipped. Compression reduces transfer size and provides no secrecy. Assume all embedded aggregates can be read.|
|Complete calendar|A full join keeps the cost of enabled store-nights even when sales are absent. All 896 actual store-nights had orders. A future empty group requires review because publication also checks minimum group size.|
|Weighted metrics|Sum total contribution and orders separately, then divide. A small store receives no extra weight. AOV is gross GMV / deliveries. On-time rate is deliveries within promise / deliveries. Refund rate is refunded rupees / gross GMV. Rounding happens after aggregation.|
|Refund switch|The cost sheet uses 22% of discounted merchandise plus fees. Subtract rider, packaging and store costs once. Alternative scenarios deduct 22% or 100% of the linked positive refund amount. A zero refund bar on Cost sheet means no extra deduction.|
|Comparison trend|The chosen band controls the headline, cards, waterfall and ranking. The line chart retains the other band for context where available. A one-week selection shows points.|
|Experiment kept separate|A store or date filter could select only buyers after treatment. Preserve all assignments and the original eight-week analysis. Weekly lift and confidence intervals come from Phase 4. Headline experiment estimates are fixed to the verified snapshot and must be updated if inputs change.|
|Public delivery|The Sites deployment serves index.html and app.py only. The stlite browser runtime loads Python and Plotly through external package services. First load needs network access and can take time. The ordinary Streamlit app can also run locally. No API key, GitHub access or raw files are required by a visitor.|

## Reproduction and QA

From the repository root, install the packages and launch the existing portable app.

```powershell
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

For regeneration, install root requirements too and reproduce Phases 2 and 4 first. Edit dashboard/app.py.in, then run the following commands.

```powershell
python scripts/package_dashboard.py
python -X utf8 tests/test_dashboard.py
```

The packager checks weekly group size, order count, calendar completeness and day/night reconciliation. The Streamlit AppTest exercises refund modes, Hyderabad totals, store selection, a single week, an unavailable night store, daytime service and the experiment. Static deployment needs only dashboard/index.html and dashboard/app.py together. Changes to the local repository do not automatically redeploy. The GitHub integration rejected the write. Public hosting uses a separate Sites repository.
