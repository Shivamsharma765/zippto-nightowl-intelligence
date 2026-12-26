**Vercel release** · Open [Ask the data](https://zippto-nightowl-intelligence.vercel.app/explore.html) using the top navigation. The [browser implementation](../dashboard/local-chat.js) shares the Python vocabulary, thresholds and evidence. The standalone instructions below describe the Python reference.

> Phase 11 update · [GitHub publication and live dashboard](../SUBMISSION.md) now include all bonuses. Older deployment notes are historical.

# Ask Zippto | Phase 10 walkthrough

[Open browser edition](../dashboard/Ask_Zippto.html) · [Actual sample replies](../reports/chat_examples.md) · [Streamlit source](../dashboard/chat_app.py) · [Engine](../dashboard/assistant_engine.py) · [Tests](../tests/test_chat.py)

## Run or demonstrate

Open dashboard/Ask_Zippto.html in a modern browser with network access. The Python app and summaries are embedded. The stlite runtime and dependencies load from external package services. If a browser blocks local JavaScript or WebAssembly, use native Streamlit. The earlier public dashboard has not been replaced.

From the repository root with Python 3.13, use the following commands. Running the already built app needs no raw files, DuckDB, API key or AI subscription.

```powershell
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/chat_app.py
```

The combined local app starts on Ask the data. Use the sidebar to return to the three original views. Chat uses explicit question filters independently of the dashboard widgets. Each reply states its own scope. Questions should contain no personal or confidential information.

### Two-minute demonstration

1. Ask **Which city loses the most per night order?** Show Hyderabad at −₹52.14 per delivery and Gurugram with the largest total loss. Explain the different denominators.
2. Ask **Night CM per order in Mumbai**, then **And Hyderabad?**, **Week 2?**, **Day?**. These preserve the metric and update a single filter. Week 2 means 5–11 October. Read the scope above each answer and open Evidence and calculation.
3. Ask **What if rider cost decreases by ₹10?**. A new question resets context. Saving ₹10 on 29,343 deliveries improves contribution by ₹293,430. The result is still −₹338,083.43. This is a mechanical scenario holding demand, fees, coverage and service quality fixed.
4. Enter **Q12**. Expand the verified SQL. Show how the left join retains users with zero night orders. Then ask **Did free delivery work?** to connect the order lift to the loss in contribution.
5. Ask **Forecast night demand**. Show the cutoff, projected total and prediction interval. Ask **Night orders in Delhi**. The bot should ask for clarification. Finish by clearing the conversation.

## What runs behind the answer?

The assistant is a constrained, retrieval-based natural-language system. It uses classical machine learning for text similarity and explicit financial calculations. It does not call an LLM, use vector embeddings from an external provider, generate fresh SQL or learn from visitors. A requirement for a specifically generative model would need a different integration.

|Stage|Implementation decision|Reason|
|---|---|---|
|Validated inputs|Reuse the 352 verified store-week-band summaries from Phase 5, the twelve Phase 3 SQL rows, and selected aggregate outputs from Phases 4, 8 and 9.|Use the same definitions as the submission. There is no customer table in the client.|
|Exact lookup|Q1–Q12, official question wording and matching titles retrieve the frozen answers and SQL. Normalized question hashes are lookup keys.|A judge can reproduce the competition answer. Hashes support matching, not access control.|
|Scope detection|Recognize an explicit city or alias, Day and Night, and one launch week numbered 1–8. Retain unrecognized words for the rejection check.|Prevents silently discarding a city such as Pune. Comparing several named cities at once is unsupported. Use a city ranking instead.|
|Language matching|Lowercase, normalize common synonyms, remove a limited filler list, then use word-count vectors with inverse document frequency fitted to labeled example phrases.|Repeated general words contribute less than rare, informative words. No model download is needed.|
|Decision rule|Require every remaining content word to appear in a candidate. Compute cosine similarity, keep the maximum score per intent, require at least 0.79 and a lead of 0.065 over the runner-up.|Conservative heuristic settings trade coverage for fewer accidental matches. They are not calibrated probabilities. No held-out language accuracy score is claimed.|
|Calculation|For ordinary metrics, filter by approved fields and sum the components before dividing. Use Decimal for displayed money and round at the end. For fixed analyses retrieve the verified population-level estimate.|A city average must be weighted by its deliveries. A city filter on a network experiment requires reanalysis. The bot declines it.|
|Evidence|Show an answer label, population or dates, financial inputs or method, and source file. For SQL lookups show the original query.|Differentiate observed values, historical break-even estimates, scenarios, forecasts and comparisons. Source paths refer to repository files.|
|Memory|Keep at most 12 question/answer pairs in Streamlit session state. Only a filter-only follow-up inherits context. A new metric begins with default filters. A refusal, scenario, ranking or fixed report clears the inherited context.|Avoid carrying an old forecast, adjustment or location into a new calculation. Clear conversation resets the session history. No chat database is created.|
|Packaging|Generate a separate portable Python app and an HTML launcher. Preserve the deployed Phase 5 edition.|A local judge can run the app without the original archive. A public release requires a separate publish operation.|

### Formula reference

- The default operating period is 28 September–22 November 2026 IST. Night is 00:00 inclusive to 04:00 exclusive. Unqualified CM, city profitability rankings and break-even use Night. Ask explicitly for Day or total contribution for other scopes.
- AOV divides gross GMV by deliveries. Net GMV subtracts the positive linked refund amount. Refund percentage divides refunded money by gross GMV. The on-time percentage includes equality with promised minutes.
- Contribution equals 22% of discounted GMV plus fees less riders, packaging and the complete enabled-store bill. No extra refund adjustment is made in that base convention. Use the original Unit economics view for refund sensitivities. Corporate net profit, taxes and lifetime value are unavailable.
- Historical break-even uses the selected period's store bill divided by variable margin per delivery, rounded up. Its default is the full eight-week service period. Forecast break-even uses four projected weeks and the recent unit margin. These are different planning questions.
- Night rider scenarios accept whole rupee increases or reductions of ₹1–₹58 per delivery and optionally one city or launch week. Baseline night rider cost is ₹58. Percentages, fractions and negative input amounts are unsupported. The same cap on increases is a product choice, not a cost estimate.
- The full-cohort fee report preserves all 42,000 assignments. The daytime comparison uses observed groups and cannot establish launch causality. The demand forecast is conditional on unchanged recent economics and covers 23 November–20 December 2026. It is not live demand.

## AI interview questions

**Where is the AI if you are not calling a generative API?** A local nearest-example classifier retrieves a labeled intent using TF-IDF cosine similarity. The reference phrases are authored, and inverse document frequencies are learned from that small corpus. Rules handle exact questions, filters and arithmetic. This is a narrow NLP assistant. Do not describe it as a trained foundation model.

**Can you explain a similarity score?** Multiply term counts by one plus the logarithm of (one plus the number of examples) divided inside the logarithm by (one plus the number containing that term). Cosine similarity is the dot product divided by both vector lengths. Matching word order can vary. Word order and negation remain weaknesses, so the engine also blocks common exclusions.

**What prevents a fabricated figure?** Only approved calculations and retrieved aggregates can produce numeric answers. No model writes a financial number. The user text never becomes SQL, Python or a file path. The SQL panel only displays saved text. A wrong intent or stale source can still produce a real but irrelevant number. Inspect the scope and evidence, and verify a high-stakes answer against the linked report.

**Could the bot reveal personal data?** The distributable contains summaries, calculation code and SQL text with column names. There are no raw customer rows, identifiers or credentials. All packaged aggregates should be treated as readable. The deny list is an extra usability control. It is not the privacy boundary.

**How did you test hallucination resistance?** The tests compare six measures across 64 city, week and band combinations to DuckDB facts. They verify official answer/SQL pairs, supported questions, context changes, refusal prompts and UI interactions. Examples include invented cities, invalid weeks, raw-record requests, unsupported forecasts and instruction overrides. A finite test set cannot guarantee every paraphrase.

**Why does the bot sometimes decline a valid question?** Unknown terms, ambiguous matches, multiple metrics and unsupported scopes trigger clarification. Rephrase as one metric plus a city and week. The engine is English-first and does not support arbitrary dates or free-form analysis. “What caused this?” needs evidence beyond a descriptive dataset.

**What would you improve next?** Collect consented, anonymized paraphrases and label a held-out evaluation set. Measure correct routing, wrong accepted answers and unnecessary refusals separately. Consider an optional model for proposing a structured intent only if required. Retain validators and deterministic calculations. No such external model is part of this release.

## Rebuild and check

Use the project and dashboard requirements. After regenerating the validated Phase 2–5 and 8–9 outputs, run the commands below. The packager reads existing summaries, so rerun the preceding phases after any dataset change. It does not fetch current data. The HTML contains the same Python source as the local app. The original Phase 5 app stays separate.

```powershell
python scripts/package_dashboard.py
python scripts/package_chat.py
python -X utf8 tests/test_chat.py
python scripts/chat_examples.py
```

The [packager](../scripts/package_chat.py) combines the [chat interface](../dashboard/chat_view.py.in), engine and report data. The [example exporter](../scripts/chat_examples.py) uses synthetic demonstration questions. Verification used Streamlit AppTest and an exact comparison of the HTML-embedded source to the Python release. The local HTML frontend was not visually checked in a browser. Session input is displayed as plain text. No external AI service receives the prompts from this implementation.
