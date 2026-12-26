> Phase 11 update · [GitHub publication and live dashboard](../SUBMISSION.md) now include all bonuses. Older deployment notes are historical.

# Development history | Local Git record

This snapshot ends at the code revision used for the M7 rebuild. The final documentation commit follows the snapshot. Run git log --reverse --format="%h %aI %s" to include later commits. Timestamps are Git author dates with their original offsets. The evidence log uses UTC. Neither clock measures hours worked.

|Commit|Recorded date and time|Saved change|
|---|---|---|
|8b3b5dd|2026-12-22T11:59:12+05:30|Protect source files and add verified extraction and column profiling|
|a93ec95|2026-12-22T12:00:39+05:30|Reconcile event copies, IST, refund parents and dimension coverage in DuckDB|
|f304361|2026-12-22T12:00:55+05:30|Cross-check raw counts with Python CSV and IST with the Kolkata time zone|
|f083d7d|2026-12-22T12:02:27+05:30|Explain evidence, cleaning decisions, open refund question and AI verification|
|c9abef0|2026-12-22T13:06:25+05:30|Build order and refund facts, allocate nightly cost and verify against raw CSV|
|cf4ec17|2026-12-22T13:08:02+05:30|Document refund alternatives, break-even and verified city economics|
|f6d49cc|2026-12-22T22:46:27+05:30|Answer 12 business questions with DuckDB and reconcile each against raw events|
|0ac8261|2026-12-22T22:51:13+05:30|Estimate customer-level ITT, decay and incremental contribution with bootstrap and HC3 checks|
|1b7abe7|2026-12-22T22:52:48+05:30|Cross-check Welch inference against raw events and document the fee decision|
|09bde95|2026-12-22T23:12:45+05:30|Build aggregate-only Streamlit dashboard, store drill-downs and reproducible view checks|
|0ed0d8c|2026-12-23T01:11:28+05:30|Add one-page CFO decision memo and city break-even walkthrough|
|875770b|2026-12-23T01:14:25+05:30|Add isolated release verification and reproduce the missing-customer error|

## How to inspect the record

- git show --stat c9abef0 shows the order-level financial pipeline and its tests.
- git show 0ac8261:scripts/experiment.sql shows the corrected zero counts. The first faulty calculation happened before that commit. The later replay is explicitly retrospective.
- git show --stat 09bde95 shows the local dashboard files. The public deployment uses a different hosting repository. GitHub rejected the upload.
- git log --all --name-only --format= -- data "*.zip" "*.parquet" returned no paths at verification. This checks local reachable Git history for those patterns. It does not audit third parties.
- [Evidence](../reports/m7_evidence.txt) records the tested SHA, eight successful entry points, 15 unit tests, 12 answer cross-checks and 26 matching output comparisons. Dashboard smoke checks and the error replay are additional checks. The PDF comparison covers extracted text and page count.

Earlier phases were implemented with Codex. Commits represent actual saved work. No new timestamps or reconstructed commits have been assigned to earlier failures.

## Vercel release milestones

- 3d3f992 connected the static build to Vercel.
- 6ca5a26 separated the lightweight overview from Python startup.
- 944412a added all six browser views and parity tests.
- 990f647 extended the clean rebuild to the client and updated the PDF destination.

The verification log identifies the implementation commit tested. Later documentation and evidence commits package those results. Use the [Git history](https://github.com/Shivamsharma765/zippto-nightowl-intelligence/commits/main/) for the full sequence.
