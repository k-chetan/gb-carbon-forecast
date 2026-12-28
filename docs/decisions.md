# Decisions log

Material decisions and deviations from the PRD / UI canvas, dated.

- 2026-11-21: Use Typst for the report instead of pandoc+LaTeX. Single binary, easy to run in CI.
- 2026-11-21: Repo artifacts are CSV/parquet files rather than the PRD's single DuckDB store. Files diff cleanly and the Actions jobs stay independent. DuckDB can still be used locally as a query tool.
- 2026-11-21: Vintage logger runs hourly and captures national fw48h only (PRD said daily, national + regional). Hourly captures give horizon-resolved 48 h comparisons. Regional operator forecasts are display-only in the app and fetched live, so logging them would add payload without evaluation value.
- 2026-11-21: Dropped the Chronos zero-shot reference model from the PRD's optional items. Scope held to baselines plus gradient-boosted quantile models.
- 2026-11-21: ruff replaces black+isort (the CO2-Dashboard convention). One tool, same 88-column style.
- 2026-11-21: New repo and new Streamlit app; CO2-Dashboard stays untouched. Its navigation/CSS/module patterns are reused here.
- 2026-11-21: Python 3.12 pinned project-wide (.python-version) for wheel compatibility across the pinned stack.
- 2026-11-21: Dropped the PRD's weekly automated retrain. The deployed model is the post-evaluation refit and the nightly job only issues forecasts, so the served model stays identical to the documented one.
- 2026-11-21: The app is a read-only consumer of committed artifacts (forecasts/latest.json). No model libraries in the deployed environment.
- 2026-11-21: Leg 2 community vintages subsampled to hourly capture cadence (the archive logs every 30 min) to match this project's own logger. Full resolution can be regenerated via scripts/build_community_vintages.py without the subsample.
- 2026-11-21: Weather features come from two archived-forecast sources with explicit lead semantics: the historical-forecast chain (short lead) and the previous-runs API (previous_day1 admissible for horizons <= 24 h, previous_day2 for <= 48 h). Availability offsets are enforced in the feature builder, not by convention.
- 2026-11-21: Eight weather grid points across the wind regions (Highlands, southern Scotland, Dogger Bank, Irish Sea, mid-Wales, SW England, London, East Anglia coast), fixed before any model saw data.
- 2026-11-21: Weather coverage finding: lead-stamped vintages (previous-runs) exist only from 2024-02/03, matching the PRD's "IFS from Mar 2024". The historical-forecast chain returns data back to 2017 but its early provenance can't be verified, so Track B trains on previous-run vintages only (common window 2024-04 to 2024-12) and the short window is reported as a finding. Pre-2021 chain data is never used.
- 2026-11-21: Track B ablation uses monthly validation folds on the common window; quarterly folds would only give two.
- 2026-11-21: Train/serve weather consistency: both training and the nightly job use previous-day-run vintages (day1 for horizons <= 24 h, day2 beyond), never the freshest run. The measured weather contribution is therefore conservative, and there is no train/serve skew. Freshest-run features noted as future work.
- 2026-11-21: Intervals conformalized (CQR, per horizon bucket) on a time-ordered calibration tail; the raw quantile heads under-covered (0.50 vs the 0.80 target) on validation.
- 2026-11-21: Static conformal offsets replaced by trailing-window conformal: offsets per issue day from the last 30 days of matured forecasts (issue-time admissible), seeded by the static offsets until enough errors mature. Static offsets decayed under regime shift (Track B validation coverage 0.32). A width-scaled variant was tried and dropped.
- 2026-11-21: Non-crossing enforced by clipping the interval heads to the median instead of sorting. Sorting silently swapped heads trained on different windows and corrupted the intervals.
- 2026-11-21: Leg 2 scoring window is 2026-07 to 2026-11 (out of sample for models trained through 2024). The 2023-2024 archive months provide the operator's own horizon curve as context, since the models trained on those targets.
- 2026-11-22: GitHub's cron scheduler proved best-effort for this repo in its first days: occurrences were dropped outright or ran hours late, while manual dispatches always ran. Mitigations, all free: workflow files re-pushed to force schedule registration, and every scheduled job given a second staggered cron entry. The jobs are idempotent or append-only, so double fires are harmless; drops surface as recorded capture gaps and, past the thresholds, as a watchdog issue. The first days' gaps were bridged with manual dispatches and are visible in the vintage manifest.
- 2026-11-29: Serving now recalibrates intervals per issue from the trailing 30 days of matured scored forecasts (seeded by the static offsets until 400 windows mature per bucket). The nightly job had shipped the static offsets that the evaluation showed decaying; the forecast JSON gains an additive `calibration` block (schema 1.1) recording the offsets applied.
- 2026-11-29: Leg 3 scores the deployed refit's issued forecasts (forecasts/history/) against the logged operator vintages at matched issue times. Re-predicting with the sealed bundles depended on frozen raw pulls and would have reported "nothing matured" at every refresh after build day. The deployed/sealed distinction is stated wherever Leg 3 is cited.
- 2026-11-29: App fixes: the cleanest-3h chip only considers windows that have not started; the forecast page warns when the served forecast is over 36 h old; captions state forecast age and that the operator curve reflects a shorter lead time; the header pill labels its counters "at last weekly scoring".
- 2026-11-29: Part 3 accumulation is projected from the measured scheduler delivery (6.8 captures/day, 14% of the designed cadence) rather than the designed hourly rate; see results/exploratory/capture_cadence.json.
- 2026-11-29: Operator-comparison claims are stated per bucket with both test p-values and the bootstrap 95% CI of the MAE difference; a pooled 7-48 h test backs any pooled statement (results/exploratory/pooled_operator_test.json). The EV use case is reported from a decision replay against both charge-on-plug-in and a fixed-timer baseline (results/exploratory/decision_replay.json), with the hindsight ceiling labelled as such.
- 2026-11-29: The Streamlit host re-reads app.py on each run but keeps imported modules cached for the life of the process, so the post-merge deploy served new app.py text with the old views/ code until a restart. app.py now drops first-party modules (views, gbcarbon) from the module cache at the top of each run; third-party imports stay cached, so the per-run cost is a few small files.
- 2026-12-05: the capture-cadence statistics were a one-off manual measurement (first-week numbers hard-coded in the report prose, which had already drifted). capture_cadence.py now runs inside make refresh and inside the weekly self-scoring job, and the report reads every cadence figure from the artifact, so the monitoring and Part 3 numbers always describe whatever has accumulated. Data capture itself was already unattended on the scheduled jobs.

## 2026-12-28: regional forward curve captured alongside the national one

The logger now also saves the regional forward 48 h curve (every region the
API reports, with its forecast generation mix) as verbatim gzipped JSON under
vintages/regional/ on the vintage-log branch, with its own manifest and gap
log. Rationale: regional vintages, like national ones, can never be
backfilled, and semester 2 may want a regional or mix-aware scheduler. The
regional leg is failure-isolated so it can never block the national capture,
which the semester 1 results depend on. Cost: about 28 KB per capture.

## 2026-12-28: commercial framing fixed for semester 2 deliverables

docs/product-case.md now holds the product framing: the wedge is calibrated,
independently verified scheduling decisions, demonstrated through one
flexible-load vertical reporting money and carbon saved per week. The final
report, slides and README take this framing into account when generated.
The README gained a short "Why this matters" section pointing to it.
