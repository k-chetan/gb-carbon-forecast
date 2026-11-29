// Semester-1 talk deck. Editable source; builds build/slides.pptx.
// Run: node slides/build_slides.js  (then LibreOffice converts to PDF)
// Numbers come from the committed artifacts named in comments; keep them in
// step with report/report.typ when anything is re-scored.

const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME_PATH);
const HORIZON = require("./_horizon_mae.json");

const THEME = {
  name: "GB Carbon",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1A201C", // ink
    lt1: "FFFFFF",
    dk2: "0F4A35", // deep green
    lt2: "F4F5F1", // paper
    accent1: "135E43", // green
    accent2: "EB6834", // orange
    accent3: "2A78D6", // blue
    accent4: "97BC62", // moss
    accent5: "52514E", // muted grey
    accent6: "84B59F", // sage
    hlink: "135E43",
    folHlink: "52514E",
  },
};
const H = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Chetan Kumar";
pres.subject = "GB Carbon-Intensity Forecaster, M.Tech semester 1";
pres.title = "Forecasting GB grid carbon intensity, 48 hours ahead";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK",
  background: { color: H.dk2 },
  objects: [],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: H.lt1 },
  objects: [
    {
      placeholder: {
        options: {
          name: "kicker", type: "body", x: 0.6, y: 0.42, w: 9.0, h: 0.4,
          fontSize: 13, color: H.accent1, bold: true, margin: 0,
        },
        text: "",
      },
    },
    {
      placeholder: {
        options: {
          name: "title", type: "title", x: 0.6, y: 0.78, w: 12.1, h: 0.85,
          fontSize: 30, color: H.dk1, bold: true, margin: 0,
        },
        text: "",
      },
    },
    {
      text: {
        text: "gb-carbon-forecast · semester 1",
        options: {
          x: 0.6, y: 7.08, w: 5.0, h: 0.3, fontSize: 10,
          color: H.accent5, margin: 0,
        },
      },
    },
  ],
  slideNumber: { x: 12.65, y: 7.08, fontSize: 10, color: H.accent5 },
});

const note = (slide, text) => slide.addNotes(text);

// Big stat card: value, unit line, description.
function statCard(slide, { x, y, w, h = 1.95, value, label, sub, color = H.accent1, fill = H.lt2 }) {
  slide.addShape("roundRect", {
    x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.08,
  });
  slide.addText(value, {
    x: x + 0.22, y: y + 0.16, w: w - 0.44, h: 0.78, fontSize: 36, bold: true,
    color, margin: 0, isTextBox: true, valign: "top", fontFace: "Arial",
  });
  slide.addText(label, {
    x: x + 0.22, y: y + 0.88, w: w - 0.44, h: 0.32, fontSize: 13, bold: true,
    color: H.dk1, margin: 0, isTextBox: true, valign: "top",
  });
  slide.addText(sub, {
    x: x + 0.22, y: y + 1.2, w: w - 0.44, h: h - 1.32, fontSize: 11.5,
    color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
}

// ---------------------------------------------------------------- slide 1
pres.addSection({ title: "Opening" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
  s.addText("M.Tech project · semester 1 of 2", {
    x: 0.9, y: 1.5, w: 8, h: 0.4, fontSize: 15, color: H.accent6, margin: 0, isTextBox: true, valign: "top",
  });
  s.addText("Forecasting GB grid carbon intensity,\n48 hours ahead", {
    x: 0.9, y: 2.0, w: 11.4, h: 1.9, fontSize: 44, bold: true, color: H.lt1, margin: 0, isTextBox: true, valign: "top",
  });
  s.addText(
    "A probabilistic forecaster built from open data, benchmarked against the grid operator at matched issue times, and running live, unattended.",
    { x: 0.9, y: 4.05, w: 10.6, h: 0.9, fontSize: 18, color: "DCE8E2", margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText(
    "Chetan Kumar · M.Tech AI & DSE, IIT Patna · November 2026      gb-carbon-forecast-go.streamlit.app",
    { x: 0.9, y: 6.6, w: 11.5, h: 0.4, fontSize: 13, color: "AFC8BC", margin: 0, isTextBox: true, valign: "top" }
  );
  note(s,
    "Good morning. My project asks one question: can open data alone forecast the carbon intensity of the British grid two days out, well enough to act on, and can I prove that honestly? (10 seconds)");
}

// ---------------------------------------------------------------- slide 2
pres.addSection({ title: "Why it matters" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Why it matters" });
  s.addText("Why it matters", { placeholder: "kicker" });
  s.addText("The same kilowatt-hour does not cost the same carbon", { placeholder: "title" });
  statCard(s, {
    x: 0.6, y: 1.95, w: 3.95, value: "2.3×",
    label: "median within-day swing",
    sub: "between a 2025 day's cleanest and dirtiest half-hour; above 2× on 68% of days",
  });
  statCard(s, {
    x: 4.69, y: 1.95, w: 3.95, value: "1.7 kg",
    label: "hindsight ceiling per charge",
    sub: "one 21 kWh charge moved from the day's dirtiest 3 h window to its cleanest (82 g/kWh median gap)",
    color: H.accent5,
  });
  statCard(s, {
    x: 8.78, y: 1.95, w: 3.95, value: "0.85 kg",
    label: "achieved in replay, per charge",
    sub: "forecast-timed charging vs charging at plug-in, replayed over 365 nights of 2025; a fixed 00:30 timer does as well",
    color: H.accent2,
  });
  s.addText(
    [
      { text: "The forecast's measurable value is against unscheduled charging, and the same arithmetic repeats for heat storage, deferrable compute and battery dispatch. ", options: {} },
      { text: "These decisions are committed 4–36 hours ahead, against a deadline, so the forecast must say how sure it is.", options: { bold: true } },
    ],
    { x: 0.6, y: 4.35, w: 12.1, h: 1.0, fontSize: 16, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText(
    "2025 published actuals, NESO Carbon Intensity API (CC BY 4.0) · replay: results/exploratory/decision_replay.json (simulation)",
    { x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 11, color: H.accent5, margin: 0, isTextBox: true, valign: "top" }
  );
  note(s,
    "The grid's carbon intensity more than doubles within a typical day. In hindsight, moving one overnight charge from the worst window to the best is worth about one point seven kilograms, but that is a ceiling nobody can collect. When I replay the decision as a driver would face it, the forecast saves about eight hundred and fifty grams a night against charging on plug-in, and a fixed midnight timer already does about as well. These choices are made hours ahead against a deadline, so the forecast has to state its own uncertainty. (25 seconds)");
}

// ---------------------------------------------------------------- slide 3
pres.addSection({ title: "Question and contributions" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Question and contributions" });
  s.addText("Research question", { placeholder: "kicker" });
  s.addText("One question, three contributions", { placeholder: "title" });
  s.addShape("roundRect", {
    x: 0.6, y: 1.95, w: 12.1, h: 1.35, fill: { color: H.lt2 }, line: { type: "none" }, rectRadius: 0.08,
  });
  s.addText(
    "Can a lightweight model built only on open data produce calibrated 48-hour forecasts of GB carbon intensity that are competitive with the grid operator at longer horizons?",
    { x: 0.95, y: 2.12, w: 11.4, h: 1.0, fontSize: 18, italic: true, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  const cards = [
    ["1 · The forecaster", "p10, p50 and p90 for 96 half-hour windows, from free public data, with the issue-time rules enforced in code"],
    ["2 · The weather answer", "a measured ablation on a window with clean forecast provenance, significance tests included"],
    ["3 · The honest benchmark", "an operator comparison built on forecast vintages, with intervals on every difference, plus an instrument that keeps collecting evidence"],
  ];
  cards.forEach(([h, b], i) => {
    const x = 0.6 + i * 4.09;
    s.addText(h, { x, y: 3.75, w: 3.85, h: 0.4, fontSize: 17, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x, y: 4.2, w: 3.85, h: 1.6, fontSize: 14, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  note(s,
    "Formally: can open data alone be competitive with the operator at the horizons that matter for planning? Three contributions come out of it: the forecaster itself, a measured answer on whether archived weather forecasts help, and a benchmark that is honest about lead time and about its own uncertainty. (15 seconds)");
}

// ---------------------------------------------------------------- slide 4
pres.addSection({ title: "Data" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Data" });
  s.addText("Data", { placeholder: "kicker" });
  s.addText("Four public sources, every pull manifested", { placeholder: "title" });
  const cards = [
    ["Grid actuals", "national half-hourly intensity, 2017 to present, from the NESO API; 99.96% exact agreement with the portal export"],
    ["Weather vintages", "previous-day forecast runs at eight GB grid points, so every weather feature carries an honest lead time"],
    ["Operator archive", "a community record of NESO's forward curves, 2023–24 and 2026, audited month by month; no 2025 coverage exists"],
    ["Own logger", "captures of the live forward curve since November 2026, gaps recorded and never backfilled"],
  ];
  cards.forEach(([h, b], i) => {
    const x = 0.6 + i * 3.07;
    s.addShape("roundRect", { x, y: 1.95, w: 2.87, h: 2.6, fill: { color: H.lt2 }, line: { type: "none" }, rectRadius: 0.08 });
    s.addText(h, { x: x + 0.2, y: 2.15, w: 2.47, h: 0.4, fontSize: 16, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x: x + 0.2, y: 2.6, w: 2.47, h: 1.8, fontSize: 12.5, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  s.addText(
    "Every raw pull lands in a manifest with its URL, pull time, row count, SHA-256 hash and coverage dates, so each number in the report traces back to a recorded file. All sources are free and attributed; the whole project runs on a budget of zero.",
    { x: 0.6, y: 4.95, w: 12.1, h: 0.95, fontSize: 15, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText("NESO CC BY 4.0 · Open-Meteo CC BY 4.0 · community archive MIT (Nick Powell)", {
    x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 11, color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
  note(s,
    "Everything is public. The operator's API for history, archived weather forecast runs whose lead times are real, a community archive of the operator's own forward curves, and my own logger. Every pull is manifested with a hash, so every number can be traced back to a recorded file. (13 seconds)");
}

// ---------------------------------------------------------------- slide 5
pres.addSection({ title: "Method" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
  s.addText("How it is built", { placeholder: "kicker" });
  s.addText("From raw pulls to a served forecast, five stages", { placeholder: "title" });
  const stages = [
    ["Ingest", "public pulls, every file manifested with a hash"],
    ["Frame", "issue-time features; 96 horizons stacked per issue"],
    ["Train", "LightGBM quantile heads; two tracks, horizon as a feature"],
    ["Calibrate", "median-clipped heads; trailing 30-day conformal offsets"],
    ["Serve", "sealed eval once; refit deployed; nightly JSON, recalibrated the same way"],
  ];
  stages.forEach(([h, b], i) => {
    const x = 0.6 + i * 2.47;
    s.addShape("ellipse", { x, y: 2.0, w: 0.52, h: 0.52, fill: { color: H.accent1 }, line: { type: "none" } });
    s.addText(String(i + 1), { x, y: 2.0, w: 0.52, h: 0.52, align: "center", valign: "middle", fontSize: 18, bold: true, color: H.lt1, margin: 0, isTextBox: true });
    if (i < 4) s.addShape("line", { x: x + 0.62, y: 2.26, w: 1.75, h: 0, line: { color: H.accent6, width: 1.5 } });
    s.addText(h, { x, y: 2.7, w: 2.3, h: 0.4, fontSize: 16, bold: true, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x, y: 3.12, w: 2.25, h: 1.5, fontSize: 12.5, color: H.accent5, margin: 0, isTextBox: true, valign: "top" });
  });
  s.addText(
    "Leakage is treated as a property of the code: availability rules live in the feature builder, and unit tests feed it poisoned futures to prove nothing leaks.",
    { x: 0.6, y: 4.9, w: 7.6, h: 1.1, fontSize: 15, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText(
    "Pinned dependencies, fixed seeds, one command rebuilds the report. The sealed artifacts never change.",
    { x: 8.5, y: 4.9, w: 4.2, h: 1.1, fontSize: 15, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText("uv lockfile · fixed seeds · make report regenerates every number", {
    x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 11, color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
  note(s,
    "The build has five stages. Manifested pulls. One feature frame per issue time, ninety-six horizons stacked, availability enforced in the builder. LightGBM quantile heads in two tracks. Calibration by trailing conformal offsets computed from matured errors. Then one sealed evaluation, a refit deploys, and the nightly job serves the JSON, recalibrated from its own scored history the same way the evaluation was. (20 seconds)");
}

// ---------------------------------------------------------------- slide 6
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Method" });
  s.addText("Models and calibration", { placeholder: "kicker" });
  s.addText("Two tracks isolate the weather question", { placeholder: "title" });
  s.addShape("roundRect", { x: 0.6, y: 1.95, w: 5.95, h: 2.2, fill: { color: H.lt2 }, line: { type: "none" }, rectRadius: 0.08 });
  s.addText("Track A · lags and calendar", { x: 0.85, y: 2.15, w: 5.4, h: 0.4, fontSize: 17, bold: true, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  s.addText("recent intensity lags, rolling means, calendar and holidays, trained on seven years of history", {
    x: 0.85, y: 2.6, w: 5.4, h: 0.75, fontSize: 13.5, color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
  s.addText("sealed MAE 37.0 gCO₂/kWh", { x: 0.85, y: 3.5, w: 5.4, h: 0.45, fontSize: 18, bold: true, color: H.accent5, margin: 0, isTextBox: true, valign: "top" });
  s.addShape("roundRect", { x: 6.75, y: 1.95, w: 5.95, h: 2.2, fill: { color: H.lt2 }, line: { type: "none" }, rectRadius: 0.08 });
  s.addText("Track B · adds archived weather", { x: 7.0, y: 2.15, w: 5.4, h: 0.4, fontSize: 17, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top" });
  s.addText("the same frame plus previous-day wind, temperature and radiation per lead, trained on the clean nine-month window", {
    x: 7.0, y: 2.6, w: 5.4, h: 0.75, fontSize: 13.5, color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
  s.addText("sealed MAE 28.1 gCO₂/kWh", { x: 7.0, y: 3.5, w: 5.4, h: 0.45, fontSize: 18, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top" });
  s.addText("Getting the 80% band to mean 80%", { x: 0.6, y: 4.5, w: 12.1, h: 0.45, fontSize: 18, bold: true, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  const steps = [
    ["Raw quantile heads", "covered only 50% on validation"],
    ["Static conformal", "decayed when the regime shifted"],
    ["Trailing 30-day offsets", "from matured errors: 80.2% on the sealed year; the nightly job now recalibrates the same way"],
  ];
  steps.forEach(([h, b], i) => {
    const x = 0.6 + i * 4.09;
    s.addText(h, { x, y: 5.1, w: 3.85, h: 0.35, fontSize: 14.5, bold: true, color: i === 2 ? H.accent2 : H.accent5, margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x, y: 5.48, w: 3.85, h: 0.95, fontSize: 13, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  s.addText("non-crossing enforced by clipping the interval heads to the median", {
    x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 11, color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
  note(s,
    "Two tracks isolate the weather question: the same lag and calendar frame, with and without archived weather. Calibration was the hardest part. Raw heads covered fifty percent. Static corrections decayed when the regime shifted. What held was recalibrating each day from the trailing month of matured errors: eighty point two percent across the sealed year. The deployed job now recalibrates the same way from its own scored forecasts. (20 seconds)");
}

// ---------------------------------------------------------------- slide 7
pres.addSection({ title: "Evaluation design" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Evaluation design" });
  s.addText("Design", { placeholder: "kicker" });
  s.addText("Scoring it honestly took three rules", { placeholder: "title" });
  s.addShape("roundRect", { x: 0.6, y: 1.95, w: 5.5, h: 4.3, fill: { color: H.lt2 }, line: { type: "none" }, rectRadius: 0.08 });
  s.addText("The trap in the obvious benchmark", { x: 0.85, y: 2.15, w: 5.0, h: 0.4, fontSize: 16, bold: true, color: H.accent2, margin: 0, isTextBox: true, valign: "top" });
  s.addText(
    "NESO's stored forecast is revised until shortly before delivery, so the archive is near-final: an answer key more than a 48-hour forecast. Scoring against it rewards hindsight.",
    { x: 0.85, y: 2.6, w: 5.0, h: 1.3, fontSize: 13.5, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  const stages = ["issued 48 h out", "revised, and revised…", "delivery: stored ≈ final"];
  stages.forEach((t, i) => {
    s.addShape("roundRect", { x: 0.85 + i * 1.72, y: 4.3, w: 1.56, h: 0.95, fill: { color: i === 2 ? H.accent2 : "E4E3DC" }, line: { type: "none" }, rectRadius: 0.06 });
    s.addText(t, { x: 0.9 + i * 1.72, y: 4.33, w: 1.48, h: 0.9, fontSize: 10.5, color: i === 2 ? H.lt1 : H.dk1, margin: 0, isTextBox: true, align: "center", valign: "middle" });
    if (i < 2) s.addText("→", { x: 2.33 + i * 1.72, y: 4.55, w: 0.3, h: 0.4, fontSize: 14, color: H.accent5, margin: 0, isTextBox: true, valign: "top" });
  });
  const rules = [
    ["1 · Issue-time protocol", "a forecast made at time T uses only data that existed at T; enforced in the feature builder, unit-tested with poisoned futures"],
    ["2 · Sealed test year", "calendar 2025 stayed untouched through development and was scored exactly once; the script refuses to run a second time"],
    ["3 · Forecast vintages", "the operator's forward curve captured at issue time: a community archive plus this project's own logger, scored at matched issues"],
  ];
  rules.forEach(([h, b], i) => {
    const y = 1.95 + i * 1.47;
    s.addText(h, { x: 6.5, y, w: 6.2, h: 0.4, fontSize: 16, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x: 6.5, y: y + 0.42, w: 6.2, h: 0.95, fontSize: 13.5, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  note(s,
    "The hard part is honest evaluation. The operator's published archive is revised until just before delivery, so in hindsight it looks nearly perfect, and scoring against it rewards hindsight. So, three rules. Every feature must have existed at issue time, enforced in code and tests. Calendar 2025 stayed sealed and was scored exactly once. And the operator comparison uses forward curves captured at the moment they were issued. (18 seconds)");
}

// ---------------------------------------------------------------- slide 8
pres.addSection({ title: "Results" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Sealed 2025 · 841,000 issue–target pairs · operator vintages: Jul–Nov 2026", { placeholder: "kicker" });
  s.addText("Close to the operator day-ahead; behind inside six hours", { placeholder: "title" });
  s.addChart(pres.ChartType.line, [
    { name: "Track A · lags + calendar", labels: HORIZON.horizon_h, values: HORIZON.track_a },
    { name: "Track B · + archived weather", labels: HORIZON.horizon_h, values: HORIZON.track_b },
    { name: "persistence (protocol lags)", labels: HORIZON.horizon_h, values: HORIZON.persistence },
    { name: "NESO stored series (near-final, context only)", labels: HORIZON.horizon_h, values: HORIZON.neso_stored },
  ], {
    x: 0.6, y: 1.9, w: 6.6, h: 4.5,
    chartColors: [H.accent3, H.accent1, H.accent2, "A9A7A0"],
    lineDataSymbol: "none", lineSize: 2,
    catAxisTitle: "horizon, hours", showCatAxisTitle: true,
    valAxisTitle: "MAE, gCO2/kWh", showValAxisTitle: true,
    catAxisTitleFontSize: 11, valAxisTitleFontSize: 11,
    catAxisTitleColor: H.accent5, valAxisTitleColor: H.accent5,
    catAxisLabelColor: H.accent5, valAxisLabelColor: H.accent5,
    catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
    catAxisLabelFrequency: 6,
    valGridLine: { color: "E4E3DC", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: H.accent5,
    catAxisTitleFontFace: "+mn-lt", valAxisTitleFontFace: "+mn-lt",
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    legendFontFace: "+mn-lt",
  });
  const stats = [
    ["−35%", "vs issue-time persistence on sealed 2025, p < 10⁻⁵ (block bootstrap and HAC-DM)", H.accent1],
    ["80.2%", "coverage of the 80% band over the unseen year, per half-hour window (a 3 h block is jointly inside 70% of the time)", H.accent1],
    ["−0.4% / +4.6%", "vs operator vintages at 7–24 h (p = 0.89, n = 19,535) and 25–48 h (p = 0.14 DM, 0.048 bootstrap, n = 24,657)", H.accent2],
    ["+2.4%", "pooled 7–48 h gap, 95% CI −0.9% to +5.9% (n = 44,192): close, but not yet equivalence at a 5% margin; inside 6 h the operator leads by 22%", H.accent2],
  ];
  stats.forEach(([v, t, c], i) => {
    const y = 1.9 + i * 1.17;
    s.addText(v, { x: 7.5, y, w: 2.1, h: 0.5, fontSize: 20, bold: true, color: c, margin: 0, isTextBox: true, valign: "top" });
    s.addText(t, { x: 9.65, y: y + 0.02, w: 3.1, h: 1.1, fontSize: 10.5, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  s.addText("Archived weather forecasts drive the gain: −42% in the matched ablation", {
    x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 12, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top",
  });
  note(s,
    "On the sealed year: thirty-five percent better than persistence, and the eighty percent band covered eighty point two percent of half-hour windows. Against the operator's real forward forecasts, captured July to November twenty twenty-six, we are level at seven to twenty-four hours, about five percent behind at twenty-five to forty-eight, and the pooled gap is two point four percent, with an interval too wide to call it equivalence yet. Inside six hours the operator is clearly better, and I report that rather than hide it. (25 seconds)");
}

// ---------------------------------------------------------------- slide 9
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("One concrete decision · simulation on historical actuals", { placeholder: "kicker" });
  s.addText("What a driver would actually save", { placeholder: "title" });
  const rows = [
    [
      { text: "strategy", options: { bold: true, color: H.lt1, fill: { color: H.accent1 } } },
      { text: "mean intensity, g/kWh", options: { bold: true, color: H.lt1, fill: { color: H.accent1 }, align: "right" } },
      { text: "saving vs plug-in, g/charge", options: { bold: true, color: H.lt1, fill: { color: H.accent1 }, align: "right" } },
    ],
    ["charge at plug-in (18:00)", { text: "154.3", options: { align: "right" } }, { text: "—", options: { align: "right" } }],
    ["fixed 00:30 timer", { text: "113.8", options: { align: "right" } }, { text: "850", options: { align: "right" } }],
    [{ text: "model p50 pick", options: { bold: true } }, { text: "114.0", options: { align: "right", bold: true } }, { text: "846", options: { align: "right", bold: true } }],
    ["model p90 pick (cautious)", { text: "113.4", options: { align: "right" } }, { text: "859", options: { align: "right" } }],
    ["perfect hindsight", { text: "107.5", options: { align: "right" } }, { text: "983", options: { align: "right" } }],
  ];
  s.addTable(rows, {
    x: 0.6, y: 2.0, w: 6.6, colW: [2.9, 1.85, 1.85],
    fontSize: 13, color: H.dk1, border: { type: "solid", color: "E4E3DC", pt: 0.5 },
    fill: { color: H.lt1 }, rowH: 0.42, valign: "middle", margin: 0.06,
  });
  s.addText("365 nights of sealed 2025 · 21 kWh charge, 3 h, done by 08:00 · attributed emissions", {
    x: 0.6, y: 4.95, w: 6.6, h: 0.55, fontSize: 11, color: H.accent5, margin: 0, isTextBox: true, valign: "top",
  });
  const points = [
    ["vs charging at plug-in", "the model recovers 846 g per charge, 86% of hindsight; its pick is dirtier than plug-in on only 2.7% of nights", H.accent1],
    ["vs the fixed timer", "nothing on average (−3 g): overnight GB intensity is reliably low, and even hindsight only beats the timer by 134 g", H.accent2],
    ["operator picks (2026 window)", "on 56 matched nights the operator's curve picks better windows: 835 g vs the model's 696 g against plug-in", H.accent5],
  ];
  points.forEach(([h, b], i) => {
    const y = 2.0 + i * 1.5;
    s.addText(h, { x: 7.55, y, w: 5.15, h: 0.35, fontSize: 14.5, bold: true, color: points[i][2], margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x: 7.55, y: y + 0.38, w: 5.15, h: 1.0, fontSize: 12.5, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  s.addText("The model's distinct contribution for this decision is the calibrated band; semester 2 targets loads where window selection itself can win", {
    x: 0.6, y: 6.6, w: 12.1, h: 0.35, fontSize: 12, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top",
  });
  note(s,
    "I replayed one concrete decision over the whole sealed year: plug in at six, need three hours of charge by eight in the morning. Against charging immediately, following the model saves eight hundred and forty-six grams a night, eighty-six percent of what a perfect forecast could get. Against a fixed half-past-midnight timer it saves nothing on average, because British nights are reliably clean, and on the twenty twenty-six window the operator's own curve actually picks slightly better windows than mine. So the honest conclusion: the value here is against unscheduled charging, and what my model adds is the calibrated band. All of this is simulation on historical actuals, not observed behaviour. (35 seconds)");
}

// ---------------------------------------------------------------- slide 10
pres.addSection({ title: "Live system" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Live system" });
  s.addText("The live instrument", { placeholder: "kicker" });
  s.addText("It evaluates itself while nobody watches", { placeholder: "title" });
  const jobs = [
    ["Hourly schedule", "captures the operator's forward curve, the vintages nobody else keeps; the platform delivers ~7 of 48 slots a day and every gap is recorded, never backfilled"],
    ["Nightly", "issues the 48 h probabilistic forecast, stamped with its true issue time; every copy archived, never edited"],
    ["Weekly", "re-scores every matured forecast from scratch, so a missed week heals itself"],
    ["Twice-daily watchdog", "opens a repository issue when anything goes stale, closes it on recovery; it caught three real stalls in week one"],
  ];
  jobs.forEach(([h, b], i) => {
    const x = 0.6 + (i % 2) * 6.15;
    const y = 1.95 + Math.floor(i / 2) * 1.85;
    s.addShape("roundRect", { x, y, w: 5.95, h: 1.65, fill: { color: H.lt2 }, line: { type: "none" }, rectRadius: 0.08 });
    s.addText(h, { x: x + 0.22, y: y + 0.14, w: 5.5, h: 0.38, fontSize: 15.5, bold: true, color: H.accent1, margin: 0, isTextBox: true, valign: "top" });
    s.addText(b, { x: x + 0.22, y: y + 0.54, w: 5.5, h: 1.0, fontSize: 12.5, color: H.dk1, margin: 0, isTextBox: true, valign: "top" });
  });
  s.addText(
    "Infrastructure cost: £0. Repository automation and free hosting, no secrets anywhere. At the measured cadence the archive still reaches ~1,500 captures (~135,000 scored windows) by June 2027, enough for bucket-level inference.",
    { x: 0.6, y: 5.85, w: 12.1, h: 0.8, fontSize: 14, color: H.dk1, margin: 0, isTextBox: true, valign: "top" }
  );
  note(s,
    "And it runs itself: vintage capture on an hourly schedule, a nightly probabilistic forecast, weekly self-scoring, and a watchdog that emails me when anything stalls. It also fails honestly. GitHub delivers about one in seven of the scheduled captures, every gap is recorded permanently, and the watchdog caught three real stalls in the first week and recorded the recoveries. Even at that measured rate the archive reaches about fifteen hundred captures by June, which is enough for the statistics I need. Infrastructure cost: zero. (25 seconds)");
}

// ---------------------------------------------------------------- slide 11
pres.addSection({ title: "Takeaway" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Takeaway" });
  s.addText("Takeaway", { x: 0.9, y: 1.15, w: 8, h: 0.4, fontSize: 15, color: H.accent6, margin: 0, isTextBox: true, valign: "top" });
  s.addText(
    "Open data gets within a few percent of the operator at day-ahead horizons, with calibrated uncertainty the operator doesn't publish.",
    { x: 0.9, y: 1.7, w: 11.5, h: 1.9, fontSize: 32, bold: true, color: H.lt1, margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText(
    "Semester 2 builds the payoff on top: a carbon-aware scheduler (duration and deadline in, recommended start window out) consuming exactly this forecast feed, aimed at loads where window selection can beat a fixed rule, while the vintage archive keeps accumulating.",
    { x: 0.9, y: 3.9, w: 11.0, h: 1.2, fontSize: 16, color: "DCE8E2", margin: 0, isTextBox: true, valign: "top" }
  );
  s.addText("Live now:  gb-carbon-forecast-go.streamlit.app\nCode and every number regenerable:  github.com/k-chetan/gb-carbon-forecast", {
    x: 0.9, y: 5.4, w: 11.0, h: 0.8, fontSize: 14, color: "CFE4D9", margin: 0, isTextBox: true, valign: "top",
  });
  s.addText("attributed emissions under NESO's methodology · national scoring only · independent research, not affiliated with NESO", {
    x: 0.9, y: 6.75, w: 11.5, h: 0.35, fontSize: 11, color: "C9DAD1", margin: 0, isTextBox: true, valign: "top",
  });
  note(s,
    "So: open data plus an honest protocol gets within a few percent of the operator at day-ahead horizons, with calibrated uncertainty the operator does not publish. Next semester a carbon-aware scheduler builds on this feed, aimed at the loads where picking windows actually beats a fixed rule. The app is live now. Thank you. (15 seconds; whole talk about three and a half minutes)");
}

(async () => {
  const out = process.env.SLIDES_OUT || "build/slides.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", path.resolve(out));
})();
