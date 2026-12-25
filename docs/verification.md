> Phase 11 update · [GitHub publication and live dashboard](../SUBMISSION.md) now include all bonuses. Older deployment notes are historical.

# AI assistance and verification | Phase 1

Codex inspected the supplied files, wrote and executed Python and DuckDB SQL, interpreted the profiles and drafted the audit. No human review is claimed. The developer should be able to reproduce the counts and explain the refund decision before submission.

## Actual errors and corrections

- The initial Python command targeted a Windows app alias. The py launcher also reported no installed interpreter. A portable Python runtime and checksum-verified DuckDB wheel were used outside the repository. The README assumes a working interpreter.
- The first audit SQL used an ambiguous city column after joining stores and orders. DuckDB rejected it. Qualifying o.city in the ranking expression fixed the error. The successful rerun produced the complete flow.
- Whole-row distinct was tested as a candidate diagnostic. It missed 2,569 copies. Comparing normalized payloads by event ID showed why it would be unsafe as a cleaning rule. This was a rejected approach, not a submitted result.

## How to challenge the output

Run tests/test_audit.py after the audit. Python's CSV reader independently counts keys, Z suffixes and non-test deliveries without SQL. A named Asia/Kolkata time-zone conversion checks the fixed offset. Additional tests check the snapshot, nulls, copy consistency, row conservation, joins, calendar and review list. Snapshot assertions detect drift, but cannot prove business intent. The fee checks describe observed consistency only. No randomization or treatment-effect claim has been made.

For a manual check, pick a repeated ID in the private ledger and compare both IST times and canonical cities. Then pick a refund in the private review list, find its parent, and compare the refund with both gross and discounted GMV. Record any human findings separately when performed.

## Phase 2 verification

Codex authored the transformation, model choices, SQL walkthrough and tests. The explicit cost-sheet benchmark is an interpretation. A second implementation using Python CSV, first-seen IDs and Decimal independently recomputed the financial totals for each city and band from raw inputs. All matched DuckDB. This checks arithmetic, not the business choice of refund liability. Five Phase 2 tests passed, including one synthetic idle store-night confined to a separate in-memory database. A tool timeout interrupted creation of the test file. Its absence was verified, it was recreated and the complete build was rerun. No manual sign-off is claimed.

## Phase 3 verification

Codex wrote the SQL and a separate Python raw CSV calculation. All 12 results matched, including numerator and denominator checks. The SQL uses Z suffixes for Q11 while Python counts legacy_pos. SQL Q06 subtracts the full calendar from pre-store contribution while Python uses enabled stores times 56 nights times INR 2,300. Q12 counts joined order IDs in SQL and uses assigned customer IDs with a Python Counter independently. Both retain 33,032 non-buyers. These implementations share the agreed business assumptions. The comparison does not validate random assignment or establish causality.

## Phase 4 verification

Codex selected the customer-level tests, wrote the SQL and analysis, and inspected weekly counts before choosing the exploratory early/late split. The first run produced 14.32% lift despite matching order totals. COUNTIF on unmatched left-join rows returned nulls, and masked-array averages omitted customers. The corrected SQL explicitly fills zero counts. Python rejects masked values, checks the Q12 denominator and reconciles weekly totals. A first placement of the new guard called a function before definition and was replaced with a direct mean calculation. The corrected run gives 14.85%. Independent raw CSV tests reproduced zero counts, weekly orders, Welch intervals, p-values and the contribution reconciliation. The baseline imbalance and undocumented allocation process remain limitations.

## Phase 5 verification

Codex generated the aggregate packaging SQL, Streamlit interface, tests and browser hosting page. The initial test selected a widget by position and selected the ranking control instead of refund treatment. The corrected test selects by label. AppTest passed. The public browser check showed the expected night total and the switch to daytime worked. A narrow browser panel clipped metrics in the initial layout, prompting responsive changes. The local preview did not respond, so the browser check used the deployed page. No human sign-off is claimed.

## Phase 6 verification

Codex drafted the decision memo, calculated store-level break-even thresholds and checked aggregate store results against Phase 2. The initial query used an invalid cost alias in DuckDB. Renaming it to expense resolved the parser error. The final PDF was checked for one page, key figures and visual layout. The four-week pilot, store tests and approval criteria are recommendations. No operational savings were observed or booked.

## Phase 7 verification

The initial isolated rebuild session ended without a saved evidence file. The next run completed from the supplied ZIP. See [recorded output](../reports/m7_evidence.txt) and the [AI disclosure](AI_USAGE.md). No claim of personal review has been added.

## Phase 8 verification

Codex built the cohort analysis, sensitivity checks, offline report and tests. An initial SQL alias caused a parse error and was changed to level_name. The first draft of the fee comparison inadvertently used total CM after allocated store costs (−₹14.16). Because the experiment holds the store calendar fixed, the correct policy measure is pre-store contribution (−₹7.47). A cross-phase guard now checks agreement with Phase 4. Five tests passed including a separate raw CSV reconstruction. The HTML was checked for embedded charts and displayed numbers in the file, without live browser interaction. Phase 7 evidence covers the prior snapshot, not this bonus.

## Phase 9 verification

Codex selected candidate models after viewing the history. A scratch comparison attempted to pad integer arrays with NaN and failed. It was corrected to use floats. Production code iterates only over available horizons. Five tests reconstructed weekly demand and costs from raw CSV, checked 70 predictions, verified interval calculations and reconciled city totals. The offline calculator was exercised with Node using mock form fields at baseline, break-even and reset. No live visual browser check was performed for this report. Only two overlapping four-week backtests are available. Phase 7 evidence predates this bonus.

## Phase 10 verification

Codex built a local TF-IDF nearest-example assistant with deterministic arithmetic, prevalidated SQL lookups and fixed analysis summaries. Early paraphrase checks declined supported wording such as total net GMV. An unqualified total-profit prompt initially defaulted to night because the band default ran before the total branch. The corrected branch calculates all-hours contribution and both bands. The regression test checks ₹13,398,800.33. Seven test methods passed, including 384 slice/measure comparisons and 30 rejection cases. The examples are synthetic prompts and real local answers. The automated tests are distinct from human review or a held-out evaluation. No public deployment of this edition occurred.
