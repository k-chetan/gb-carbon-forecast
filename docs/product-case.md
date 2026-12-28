# Product case

This note fixes the commercial framing of the project so that the final
report, the final slides and the README all tell the same story. Semester 1
proved the machinery. Semester 2 should present it as the foundation of a
product, and every deliverable generated from here on takes this framing
into account.

## Objective, restated

Build and prove the two things a carbon-aware scheduling product needs and
that nobody currently sells:

1. **Calibrated decisions.** Point forecasts of grid carbon intensity are
   free (the operator publishes one) and widely sold. What loads actually
   need is a decision with a confidence statement attached: "charge in this
   window and you will be within X g/kWh of the best choice, 80% of the
   time". That requires calibrated uncertainty, which this project ships
   and measures.
2. **Independent verification.** Every provider in this market grades its
   own homework. The vintage archive and matched-issue scoring here form a
   tamper-evident, git-anchored record of what any forecaster claimed at
   issue time versus what happened. As hourly carbon matching moves into
   corporate reporting, the numbers companies buy will need auditing, and
   an audit layer has no incumbent.

## Why the timing works

Hourly matching of clean supply to demand (24/7 carbon-free energy) is
moving from a Google pledge toward mainstream reporting practice, and the
GHG Protocol reform discussion points the same way. When reporting goes
hourly, demand appears for two things at once: forward-looking hourly
decisions and assurance of the hourly numbers.

## What the pitch is not

Be honest about the crowded part of the market, because an informed
investor or examiner will raise it:

- The operator's forecast is free and better inside 6 hours. "A better
  forecast" is not the product.
- Electricity Maps and WattTime already sell carbon-intensity data; the
  open-source Carbon Aware SDK runs in production at large firms.
- Published research argues schedulers capture most savings even with
  imprecise carbon data, and that marginal-versus-average intensity is
  unresolved. The regional captures (with generation mix, logged since
  28 December 2026) give this project a data trail to engage that debate.

The defensible assets are the accumulated vintage archive, the verified
public track record, and calibration. The pitch leans on those, never on
model accuracy alone.

## The showcase vertical

One flexible-load case, carried end to end: scheduling an EV depot or heat
storage against both carbon and cost (day-ahead or Agile prices), reporting
money and kilograms of CO2 saved per week against a run-now baseline, a
fixed timer and the operator's curve, measured prospectively by the same
audit machinery. Unit economics, not a dashboard.

## What the final deliverables must carry

- **Report (May 2027):** the objective above in the introduction; the
  verification layer presented as a contribution in its own right, not
  plumbing; the scheduler results in money and carbon per week; the honest
  competitive paragraph.
- **Slides:** one slide on the market timing and wedge, one on the measured
  savings, one on the audit trail as the trust asset.
- **README:** the "Why this matters" section states the commercial case in
  three sentences; the rest stays technical.
- **Evidence to accumulate first** (from the December 2026 activity review):
  the prospectively logged scheduler decisions, the weekly model-versus-
  operator series, the shadow interval method, and the regional and mix
  captures.
