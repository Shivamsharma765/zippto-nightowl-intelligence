# Five-minute walkthrough and defence

Use the [live app](https://zippto-nightowl-intelligence.vercel.app/explore.html) and keep the [memo](../reports/Zippto_CFO_memo.pdf) open. [Detailed Q&A](walkthrough.md) covers the first seven phases. The notes below tie the bonus features to the decision.

## 1. Establish the loss

Start with Unit economics for all cities and eight weeks. Show 29,343 delivered night orders at −₹21.52 each. Switch to day for ₹97.17. Use Store explorer to check how much an average hides. Night means midnight through 03:59 IST. Convert UTC before classifying. Count delivered non-test orders once. Refunds are separate events linked to the purchase. Counting them again would inflate delivery volume.

**Why is the base case generous?** The cost sheet uses gross delivered value for goods margin. It does not say who funds refunds. Switch from the cost sheet to a 22% reversal and then full platform loss. Night CM falls to −₹24.36 and −₹34.44 respectively. Never stack those two alternatives. The decision survives both. The ₹1.43 million before fixed night costs is positive, so closing hours without actually saving enough costs could hurt contribution.

## 2. Explain the fee decision

Use Fee experiment. Keep all 42,000 assigned customers including zeros. A buyer-only comparison conditions on the outcome the offer could change. A 50/50 split is plausible (p = 0.339 under that assumption). Pre-period activity was imbalanced even after multiple-testing adjustment. Show the [adjusted checks](../reports/experiment/adjusted.csv). Assignment logs are unavailable.

Lift was 14.85% (95% CI 10.09% to 19.83%). Night contribution fell ₹12.48 per assigned customer (95% CI for the difference −₹14.16 to −₹10.80). Lost fees outweighed the demand benefit. Shared capacity was already open in both arms. This comparison cannot price a shutdown.

**Why suspect novelty?** Lift fell from 31.90% in weeks 1–2 to 9.37% later. Compare each person's weekly rate across windows and then compare that change across arms. The gap shrank by 0.01756 orders per customer per week. The split was exploratory. Fading is observable, its cause is uncertain.

## 3. Test the daytime explanation

Select Daytime behaviour and switch between orders and GMV. Of 8,968 night buyers, 7,740 also bought by day. Daytime GMV per person was ₹1,976.54 versus ₹1,978.02 for the other 33,032 people. Frequency was 3.439 versus 3.437. Include zeros to avoid overstating demand. Combined CM was positive at ₹263.46 per night buyer but ₹70.64 lower than in the comparison group.

**Did nights cannibalise day orders?** Relative pre/post change was −0.053 orders (95% CI −0.114 to +0.008). A small decline remains plausible. Buyers chose their cohort through their behaviour. Randomise availability across comparable stores to test displacement, accounting for spillovers.

## 4. Challenge the forecast

Show Demand forecast and open the model comparison. Eight weeks offer little evidence for complex seasonality. Compare five models by rolling forward in time, giving equal weight to each horizon. Last week won with MAE 95.34 and pooled WAPE 2.63%. Only two overlapping full windows were available.

The 95% range of 12,585–15,719 deliveries assumes independent normal weekly changes with no drift. Forecast weeks share shocks. The total uses their joint uncertainty. Costs and mix are held fixed. This is a forecast at the dataset cutoff, not observed December sales.

Move the slider from 14,152 to 20,900. Projected CM starts at −₹332,682.67. Each order contributes about ₹49.30 before ₹1,030,400 fixed costs. Divide fixed cost by the unrounded rate and round up. A nonpositive rate cannot cover fixed costs. Scenarios change the arithmetic without retraining the model.

## 5. Demonstrate evidence and limits

Ask “Night orders in Mumbai”, then “And Hyderabad?” (5,061). Ask “Q6” and open the SQL. Try “Customer phone numbers” to demonstrate refusal. TF-IDF matches wording to supported intents. Calculations use a fixed aggregate snapshot. There is no arbitrary SQL execution or generative model. A wrong intent is possible. Read back the scope and compare evidence before relying on an answer.

**Why separate filters?** Operations filters change the transaction slice. Applying them to the experiment could remove non-buyers, and applying them to the forecast would imply a model fitted to that slice. Independent screens preserve each denominator. Ask the data takes its scope from the question.

**What did AI actually do?** Codex generated code, ran tests, drafted analysis and published the release. Show [the correction log](AI_USAGE.md) and [clean rebuild](../reports/release_evidence.txt). Explain one error and the check that caught it. Claim only manual checks you personally performed. A reproducible number can still reflect a debatable business assumption.

## 6. Explain the Vercel release

**Where is the report?** Use the [combined PDF](../reports/Zippto_Full_Report.pdf). Page 1 is the original CFO memo. Page 2 covers M1, M4 and M7. Page 3 indexes the answers and gives the shared DuckDB setup. Pages 4–7 pair all 12 questions with their tables, methods and SQL. Its Dashboard link opens [the six-view Vercel app](https://zippto-nightowl-intelligence.vercel.app/explore.html). The [overview](https://zippto-nightowl-intelligence.vercel.app/) is a separate summary.

**What changed?** The earlier browser build downloaded a Python runtime and loaded Streamlit and Plotly before displaying results. Python still cleans the orders, runs the statistical analysis and creates the verified reference release. The new page embeds 352 base summaries, 1,152 hour and assignment aggregates, and distinct buyer counts for 36 contiguous week ranges. JavaScript draws the charts and recalculates filtered results locally. Plotly downloads when I expand a chart. The Streamlit version remains available from the footer.

**How fast is it?** The latest three requests gave median transfer times of 0.475 seconds for the overview and 0.390 seconds for the dashboard. The dashboard transferred about 124 KB compressed. The samples measure HTTP downloads only. They cannot establish identical load times, a speedup factor or time to first interaction. The reliable improvement is that the initial view no longer waits for Python.

**How do I know the numbers survived the rewrite?** Show the [test results](../reports/release_evidence.txt). The tests compare 64 city, window and week combinations across six metrics with Python. They also check all 12 SQL answers, unsupported requests and follow-ups. Five geographical scopes times two windows times three refund assumptions give 30 contribution comparisons. These use shared underlying data, so the independent raw CSV checks for the original SQL are important.

**What should I demonstrate?** Select Hyderabad, then Store explorer and Store 04. Expect 1,298 night deliveries and a loss of ₹48.53 each at the default cost sheet. Reset filters, switch to Full refund loss and show the network loss of ₹34.44 per delivery. Expand the forecast chart to demonstrate zoom. Ask “Forecast night demand” and compare 14,152 deliveries with the forecast panel. Open the evidence. Explain that the model was trained at the historical cutoff.

**What could still fail?** Expanded Plotly charts need network access. The core figures and local chatbot work from the embedded snapshot. A snapshot must be regenerated when the input changes. A local retrieval model can misclassify a question. Read the scope and check the cited table before using the result.

## 7. Defend the dashboard filters

**Which URL should I submit?** For a form listing Streamlit as an approved platform use the [hosted Streamlit app](https://zippto-nightowl-intelligence.vercel.app/streamlit.html). It runs Streamlit in the browser via stlite. Include the [fast JavaScript client](https://zippto-nightowl-intelligence.vercel.app/explore.html) as a companion. Both use the same validated data. The first Streamlit load needs a Python download.

**How do I verify my starting point?** Select all cities, all stores, Night, all groups, weeks 1–8 and Cost sheet. The 29,343 deliveries had gross merchandise value of ₹1,39,40,154.26. AOV divides this total by deliveries. Neither GMV nor repeat rate changes when switching refund conventions.

**Why is repeat rate 85.72%?** Of 8,968 distinct night buyers, 7,687 had at least two delivered night orders. Recalculate within the active group, location, hours and weeks. A buyer ordering once in week 1 and once in week 2 repeats across the fortnight even though they never repeat within either week. Precompute distinct counts for all 36 ranges before publication. This costs extra download bytes but avoids publishing customer IDs.

**What happens at 04–05?** The four bands include their named hours in IST. For example, 22–23 covers 22:00 through 23:59. No delivered orders appear from 04:00 through 05:59 during launch. Show zero volume and GMV. The per-order and repeat denominators are zero, so those rates are undefined. The data alone cannot establish why.

**Why keep two experiment views?** With the default night window, Control shows 13,589 orders and Free delivery shows 15,754. The order breakdown retains each order’s original allocation of store costs. Filtering must never charge the full nightly bill to each group. Coverage counts overlap across groups. Use the Fee experiment tab to estimate effects per assigned user with all 42,000 assignments, including non-buyers. Chat scopes come from the user's question and do not inherit operational filters.

**How were the new controls checked?** Three geographic and time selections × five window settings × three group settings gave 45 comparisons against separate DuckDB queries. Both buyer counts, deliveries, GMV and contribution were checked. The automated Streamlit test also exercises empty hours, assignment changes and store selection.
