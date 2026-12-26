> Phase 11 update · [GitHub publication and live dashboard](../SUBMISSION.md) now include all bonuses. Older deployment notes are historical.

# M7 | AI use, corrections and evidence

## Disclosure for the evaluator

The participant supplied the competition brief, data, questions, repository and preferred stack, set the constraints and directed the work in phases. OpenAI Codex provided substantial implementation and analytical assistance throughout. It inspected the archive, generated and ran Python and SQL, selected statistical methods, diagnosed errors, wrote tests, built the Streamlit interface, deployed the public dashboard, drafted the CFO memo and prepared this disclosure and rehearsal material.

The automated checks and both implementations were authored by Codex. Separate code paths can catch programming errors while sharing the same mistaken business assumption. There is no documented independent human audit or participant sign-off. Git author settings alone do not establish personal authorship. The prompts below are condensed descriptions from the conversation. No reconstructed chat transcript, retroactive approvals or artificial milestones are presented.

## Task record

|Participant direction, paraphrased|AI contribution and evidence|Question still open|
|---|---|---|
|Preserve source data and audit the issues|[Source checks](../scripts/audit.py), [quality SQL](../scripts/checks.sql) and [counts](../reports/flow.csv)|Which anomalies were intentional cannot be inferred.|
|Build cleaned tables and explain refunds|[Order and cost transformations](../scripts/economics.sql) and [reconciliation](../tests/test_economics.py)|Who funds the merchandise refund?|
|Answer all 12 questions|[SQL](../scripts/answers.sql) and a [second calculation from CSV](../tests/verify_answers.py)|Correct arithmetic still depends on the definitions.|
|Test the experiment and incremental economics|[Customer-level SQL](../scripts/experiment.sql), [inference](../scripts/experiment.py) and [raw checks](../tests/test_experiment.py)|Target allocation and assignment generation are undocumented.|
|Build and publicly deploy the dashboard|[Packaging](../scripts/package_dashboard.py), [app tests](../tests/test_dashboard.py) and [live app](https://zippto-nightowl-intelligence.vercel.app/)|A hosted snapshot requires regeneration after input changes.|
|Write the CFO recommendation|[One-page memo](../reports/Zippto_CFO_memo.pdf) and [rationale](cfo_walkthrough.md)|Which shifts can actually be removed without service harm?|
|Document AI mistakes and prepare the walkthrough|[Replay](../tests/replay_denominator.py), [verification run](../reports/m7_evidence.txt) and [practice guide](walkthrough.md)|Understanding must be demonstrated by the participant.|

## The error that changed the result

The first experiment implementation gave **14.32%** lift while Q12 gave **14.85%**. Both counted the same orders. The customer table used a left join to all eligible deliveries. For people with no delivery in any week, the joined night flag was NULL. In this DuckDB calculation COUNTIF over entirely missing flags returned NULL. The NumPy masked mean omitted those customers. Existing daytime-only buyers still had valid zero night counts.

|Arm|Orders|Excluded by mistake|Flawed denominator|Correct denominator|Correct mean|
|---|---:|---:|---:|---:|---:|
|Control|13,589|876|20,026|20,902|0.650129|
|Free delivery|15,754|790|20,308|21,098|0.746706|

The error dropped 1,666 people. The larger group of 33,032 includes everyone with zero night purchases, even if they bought during the day. Confusing these populations gives the wrong explanation. Both flawed means went up, with a larger proportional inflation in control. The estimated relative lift fell by about 0.53 percentage points.

The fix uses COALESCE(COUNTIF(nt), 0), including every weekly count. Python rejects masked values and checks the assigned totals, order sums and mean difference against Q12. The [replay](../tests/replay_denominator.py) compares the SQL equivalent of skipping missing values with the corrected calculation. This diagnostic was written in Phase 7. It recreates the mechanism without claiming the original broken script was saved. The [raw test](../tests/test_experiment.py) independently initializes every assigned user to zero.

## Other genuine corrections

|Observed failure|What changed|Evidence and limits|
|---|---|---|
|The audit SQL referenced an ambiguous city after joining stores.|Qualify the order label as o.city and keep the store label as canonical.|[Corrected SQL](../scripts/checks.sql) and [crosswalk](../reports/cities.csv). The error stopped execution.|
|A new experiment guard called compare before its definition.|Check the NumPy arm means directly against the known fractions.|[Corrected guard](../scripts/experiment.py). This was an execution failure, separate from the denominator bug.|
|The first app test addressed a dropdown by position and selected the ranking control.|Select by widget label and check the exact totals for all three refund policies.|[Dashboard test](../tests/test_dashboard.py). The original test failed before validating the refund switch.|
|The narrow live layout clipped the KPI numbers.|Wrap cards and stack charts on small screens. Codex inspected the revised public view.|[Template](../dashboard/app.py.in). Browser inspection was performed during Phase 5. AppTest checks values, not pixel layout.|
|The first CFO query failed at a cost alias.|Rename the alias to expense and rerun the city checks.|[PDF generator](../scripts/cfo.py). Page count and text checks supplement the earlier visual inspection.|

The [phase log](verification.md) records context. The original console failures occurred during development. The local commits usually contain the corrected versions. Whole-row DISTINCT was a rejected diagnostic, never the final cleaning method. Missing Python, the GitHub 403 and preview connectivity were environment or access problems. Refund funding and equal allocation are assumptions. None is counted as an invented AI mistake.

## Evidence and boundaries

- [Recorded run](../reports/m7_evidence.txt) lists runtime versions, archive hash, commands, results and output comparisons. [History](development_history.md) provides the local Git sequence. The separate public hosting repository contains the aggregate dashboard. No GitHub push succeeded in this workflow.
- [Rebuild script](../scripts/verify_release.py) uses a temporary directory, starting from the supplied ZIP. It copies scripts, tests and the dashboard template, removes the generated app only from its scratch copy and recreates the reports. It compares text after newline and BOM normalization, and extracted single-page PDF text. This does not certify visual identity, human review or an identical binary PDF. Private Parquet files are validated through tests rather than published.
- Use Python 3.13.9 on Windows with Segoe UI, the root and dashboard requirements, reportlab==5.2.0 and pypdf==7.4.2. Run from the repository root without Python optimization. The evidence file is refreshed by a full run. Reproducibility checks deliberately target v1.1.
- Raw files and event-level outputs stay local. The published client contains readable weekly aggregates. No raw redistribution permission was identified. Never display account credentials or customer rows during a public walkthrough.

```powershell
python tests/replay_denominator.py
python -X utf8 scripts/verify_release.py "C:\path\to\1797833337810-zippto_night_owl_v1.1.zip"
git log --reverse --format="%h %aI %s"
git ls-files data
```

The quick replay uses the existing processed data. A full rebuild requires the original ZIP. If a reviewer asks what you checked personally, describe only actions you actually performed. Future manual review should record the date, check, expected value, actual observation and reviewer separately.


## Phase 11 release

Codex assembled the six views, wrote the integrated test and documentation, ran the clean rebuild and published the code and site. The initial test targeted a radio by position. It selected the wrong control once the main pane contained a second radio. The corrected test scopes selectors to the sidebar and main pane. Codex also asserted a second chat response after asking only one question. Adding the Hyderabad follow-up fixed the IndexError and checked its actual answer. These were test mistakes. See [the corrected test](../tests/test_release.py) and [release results](../reports/release_evidence.txt). No participant review is implied.

## Vercel and final review

Codex implemented the responsive overview and JavaScript client, adapted the local TF-IDF engine, connected GitHub and Vercel, tested all six production views and updated the evidence and walkthrough. The participant requested the design and speed changes. These checks were automated or performed by Codex.

A first test importer tried to read dynamic Python expressions as literal expected answers. After that error was fixed it incorrectly classified two valid UI questions, Mumbai night orders and Q6, as refusal cases. Codex restricted the importer to the intended supported and rejection lists and kept the generated 64-slice comparisons separate. See [the importer](../tests/test_fast.py) and [browser logic tests](../tests/fast.mjs). The final review also found an obsolete dashboard link in the CFO PDF. The generator and verifier now check the PDF link directly.

## M5 review

The participant identified missing metrics, granular hours, assignment controls and the platform disclosure. Codex implemented the [aggregate exporter](../scripts/segments.py), both clients and checks. The first full comparison flagged four files despite matching calculations. Sorting the repeat lookup keys fixed unstable serialization. The underlying segment values compared equal before and after sorting. The empty 04–05 check also revealed that DuckDB countif on an empty set returned null. The check now treats empty counts as zero and leaves fractions with zero denominators undefined.

## Final review correction

AI initially covered GMV per assigned customer but missed a separate AOV interval. Comparing the output to M4 exposed the missing denominator. AI added a customer-level ratio calculation and a covariance-based test in tests/test_experiment.py. The test passed. The correction prevents an unsupported claim about larger baskets. AI also drafted the courier SVG, report appendix and draft form text. The participant must personally verify and explain the work before attesting.
