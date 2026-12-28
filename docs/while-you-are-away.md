# While you are away

Everything time-dependent runs by itself on GitHub Actions. The vintage
logger is scheduled twice an hour (minutes 17 and 47) to save NESO's forward
48 h forecast; GitHub delivers schedules best-effort, currently around 5
captures a day, and every missed slot is recorded as a permanent gap. Since
28 December each run also saves the regional forward curve (every region
the API reports, with its forecast generation mix), gzipped under
vintages/regional/ with its own manifest; a regional failure never blocks
the national capture. The
nightly job issues the model's own 48 h forecast (scheduled 03:07 and 04:37
UTC, often delivered later; the JSON carries its true issue time).
Self-scoring runs every Sunday and re-scores whatever has matured, and a
twice-daily watchdog checks that captures and forecasts are fresh.

If something goes stale, the watchdog opens a GitHub issue called
**PIPELINE STALE** on the repo. GitHub emails you about issues on your own
repository, so a broken pipeline shows up in your inbox. The watchdog closes
the issue itself when things recover. A keepalive commit stops GitHub from
disabling the schedules during long quiet periods.

The one thing worth checking roughly once a month is the `vintage-logger`
badge at the top of the README. Green means the pipeline is alive and the
comparison data is still growing.

Before submission, run `make refresh` (see the README) to re-score the
prospective comparisons with everything collected since the build and
rebuild the report. The frozen sealed-test results do not change.
