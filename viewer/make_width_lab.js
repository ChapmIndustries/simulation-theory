/* make_width_lab.js: the narrow channel behind the "width laboratory" of explorer lesson 7.
 *
 * Lesson 7's long run (viewer/make_channel_reference.js) is a channel with 24 fluid rows. This script runs the same
 * world with 12 fluid rows (48 x 14, same seeds, same force threshold) so the page can ask: halve the width, and
 * what happens to the flow? Two predictions for the narrow channel were written down before it was run
 * (runs/2026-12-13_width_lab_registration.md):
 *   A  textbook: no-slip walls half a row beyond the last fluid row, viscosity 0.6801 from the registered runs;
 *   B  wall correction carried over: the virtual wall position and the viscosity from the bend, both as measured
 *      in the 24-row long run (the "spread" of runs/2026-12-13_explorer_channel_reference.json), nothing refitted.
 * Both are stated for the number Q = 8 rho u_max / (F W^2), W = rows x sqrt(3)/2, which no-slip theory puts at 1/nu
 * whatever the width. F and rho are each run's own integer counts; u_max is the peak of a free quadratic through all
 * rows, the same routine as the wide run.
 *
 * Usage: node viewer/make_width_lab.js REFERENCE.json    four seeds side by side, prints the laboratory JSON
 *        node viewer/make_width_lab.js --quick           the 600-block record of the narrow channel (tests)
 *        node viewer/make_width_lab.js --predict REFERENCE.json   the two predictions only (no narrow run)
 *        node viewer/make_width_lab.js --one SEEDTEXT BLOCKS WARM   one record of the narrow channel
 * The output is stored as runs/2026-12-13_width_lab.json; its "page" object is embedded in viewer/explorer.html.
 */
"use strict";
const fs = require("fs");
const { spawn } = require("child_process");
const R = require("./make_channel_reference.js");

const NARROW = { ...R.WIDE, h: 14 };
const FULL = { blocks: 40000, warm: 500 };
/** Second stage (runs/2026-12-13_width_lab_registration_2.md): 16 and 20 fluid rows, same cell-ticks as the 12-row run. */
const MIDDLE = { 16: { blocks: 30000, warm: 500 }, 20: { blocks: 24000, warm: 500 } };
const QUICK = { blocks: 600, warm: 300 };
const NU_A = 0.6801, NU_A_SD = 0.0048; // runs/2026-12-12_fhp_poiseuille.md, 32 rows
const T95_3DOF = 3.182; // two-sided 95% point of Student's t with 3 degrees of freedom (four seeds)
const ROW = Math.sqrt(3) / 2;

const stat = (xs) => {
  const mean = xs.reduce((a, b) => a + b, 0) / xs.length;
  const sd = Math.sqrt(xs.reduce((a, b) => a + (b - mean) ** 2, 0) / (xs.length - 1));
  return { mean, sd, se: sd / Math.sqrt(xs.length), n: xs.length };
};

/** F, rho, peak speed and Q of one record (any number of rows). */
function measures(rec) {
  const n = rec.row_mass.length, f = R.freeFit(rec), p = R.predicted(rec, NU_A), W = n * ROW;
  return { force_per_cell_tick: p.force_per_cell_tick, density: p.density, width: W, u_max: f.centre_quad,
    Q: 8 * p.density * f.centre_quad / (p.force_per_cell_tick * W * W), nu_curvature: f.nu_curvature,
    slip_rows: f.slip_rows, mach: f.centre_quad / Math.SQRT1_2 };
}

/** Predictions for Q in a channel of n fluid rows, from the wide run's stored spread. */
function predictions(ref, n) {
  const s = ref.spread.slip_rows, nu = ref.spread.nu_curvature;
  const shift = s.mean + 0.5; // rows from the textbook wall (half a row beyond the last fluid row) to the virtual wall
  const weff = n + 2 * shift;
  const QB = (weff / n) ** 2 / nu.mean;
  // Standard error carried by B: slip and bend viscosity, each sd / sqrt(seeds), treated as independent (they come
  // from the same fits, so this is rough).
  const relB = Math.hypot(4 * (s.sd / Math.sqrt(s.n)) / weff, (nu.sd / Math.sqrt(nu.n)) / nu.mean);
  return { rows: n, A: { Q: 1 / NU_A, se: (NU_A_SD / NU_A) / NU_A, nu: NU_A, wall_shift_rows: 0 },
    B: { Q: QB, se: QB * relB, nu: nu.mean, wall_shift_rows: shift, effective_rows: weff } };
}

/** Model C, written down before the 16- and 20-row channels were run: Q(n) = q0 (1 + x / n)^2, with q0 and x
 * (twice the wall shift, in rows) solved from the measured Q at 12 and 24 rows. One solution per seed (seed i of
 * the 12-row run with seed i of the 24-row run), so the prediction carries a seed-to-seed standard error. */
function modelC(q12, q24, n) {
  const r = Math.sqrt(q12 / q24), x = (r - 1) / (1 / 12 - r / 24), q0 = q24 / (1 + x / 24) ** 2;
  return { x, q0, Q: q0 * (1 + x / n) ** 2 };
}
function predictionsC(lab, n) {
  const per = lab.narrow.map((s, i) => modelC(s.Q, lab.wide[i].Q, n)), q = stat(per.map((p) => p.Q));
  const m = modelC(lab.summary.narrow.Q.mean, lab.summary.wide.Q.mean, n);
  return { rows: n, Q: m.Q, se: q.se, wall_shift_rows: m.x / 2, nu: 1 / m.q0, per_seed: per.map((p) => p.Q) };
}

function child(args) {
  return new Promise((resolve, reject) => {
    const p = spawn(process.execPath, [__filename, ...args], { stdio: ["ignore", "pipe", "inherit"] });
    let out = "";
    p.stdout.on("data", (d) => { out += d; });
    p.on("close", (code) => (code === 0 ? resolve(JSON.parse(out)) : reject(new Error("child failed: " + args.join(" ")))));
  });
}

async function main() {
  const args = process.argv.slice(2);
  if (args[0] === "--one") { console.log(JSON.stringify(R.record(args[1], Number(args[2]), Number(args[3]), NARROW))); return; }
  if (args[0] === "--rows-one") { console.log(JSON.stringify(R.record(args[2], Number(args[3]), Number(args[4]), { ...R.WIDE, h: Number(args[1]) + 2 }))); return; }
  if (args[0] === "--predict2" || args[0] === "--rows") {
    // --predict2 LAB.json REF.json: A, B and C for 16 and 20 rows.   --rows N LAB.json REF.json: run N rows, judge them.
    const k = args[0] === "--rows" ? 2 : 1, lab = JSON.parse(fs.readFileSync(args[k], "utf8")), ref2 = JSON.parse(fs.readFileSync(args[k + 1], "utf8"));
    const pr = (n) => ({ ...predictions(ref2, n), C: predictionsC(lab, n) });
    if (args[0] === "--predict2") { console.log(JSON.stringify({ 16: pr(16), 20: pr(20) }, null, 1)); return; }
    const n = Number(args[1]), cfg = MIDDLE[n], ch = { ...R.WIDE, h: n + 2 };
    const quick2 = R.record(R.SEEDS[0], QUICK.blocks, QUICK.warm, ch);
    const rs = await Promise.all(R.SEEDS.map((s) => child(["--rows-one", String(n), s, String(cfg.blocks), String(cfg.warm)])));
    const seeds = rs.map((r) => ({ seed_text: r.seed_text, tip_hash: r.tip_hash, firings_after_warm: r.firings_after_warm, counted: r.counted,
      total_mass: r.total_mass, row_mass: r.row_mass, row_px2: r.row_px2, ...measures(r) }));
    const q = stat(seeds.map((s) => s.Q)), P = pr(n), verdict = {};
    for (const name of ["A", "B", "C"]) { const z = (q.mean - P[name].Q) / Math.hypot(q.se, P[name].se); verdict[name] = { z, agrees: Math.abs(z) <= T95_3DOF }; }
    console.log(JSON.stringify({ channel: ch, blocks: cfg.blocks, warm: cfg.warm, page: rs[0], quick: quick2, seeds, Q: q, predictions: P, verdict,
      u_max: stat(seeds.map((s) => s.u_max)), mach: stat(seeds.map((s) => s.mach)) }, null, 1));
    return;
  }
  if (args[0] === "--quick") { console.log(JSON.stringify({ quick: R.record(R.SEEDS[0], QUICK.blocks, QUICK.warm, NARROW) })); return; }
  const ref = JSON.parse(fs.readFileSync(args[args[0] === "--predict" ? 1 : 0], "utf8"));
  const pred = predictions(ref, NARROW.h - 2), predWide = predictions(ref, R.WIDE.h - 2);
  if (args[0] === "--predict") { console.log(JSON.stringify({ narrow: pred, wide: predWide }, null, 1)); return; }
  const quick = R.record(R.SEEDS[0], QUICK.blocks, QUICK.warm, NARROW);
  const recs = await Promise.all(R.SEEDS.map((s) => child(["--one", s, String(FULL.blocks), String(FULL.warm)])));
  const narrow = recs.map((r) => ({ seed_text: r.seed_text, tip_hash: r.tip_hash, firings_after_warm: r.firings_after_warm, counted: r.counted,
    total_mass: r.total_mass, row_mass: r.row_mass, row_px2: r.row_px2, ...measures(r) }));
  const wide = ref.seeds.map((s) => ({ seed_text: s.seed_text, ...measures(s) }));
  const qn = stat(narrow.map((s) => s.Q)), qw = stat(wide.map((s) => s.Q));
  const judge = (p) => { const z = (qn.mean - p.Q) / Math.hypot(qn.se, p.se); return { z, agrees: Math.abs(z) <= T95_3DOF }; };
  const a = judge(pred.A), b = judge(pred.B);
  const outcome = a.agrees && !b.agrees ? "O1" : b.agrees && !a.agrees ? "O2" : !a.agrees && !b.agrees ? "O3" : "O4";
  const col = (xs, k) => stat(xs.map((s) => s[k]));
  const side = (xs) => ({ force_per_cell_tick: col(xs, "force_per_cell_tick"), density: col(xs, "density"), u_max: col(xs, "u_max"), Q: col(xs, "Q"),
    nu_curvature: col(xs, "nu_curvature"), slip_rows: stat(xs.map((s) => (s.slip_rows[0] + s.slip_rows[1]) / 2)), mach: col(xs, "mach") });
  console.log(JSON.stringify({
    channel: NARROW, wide_channel: R.WIDE, blocks: FULL.blocks, warm: FULL.warm, t95: T95_3DOF,
    page: recs[0], quick, narrow, wide,
    summary: { narrow: side(narrow), wide: side(wide), predictions: pred, predictions_wide: predWide, A: a, B: b, outcome,
      speed_ratio_wide_over_narrow: stat(wide.map((s, i) => s.u_max / narrow[i].u_max)),
      speed_ratio_no_slip: stat(wide.map((s, i) => 4 * (s.force_per_cell_tick / s.density) / (narrow[i].force_per_cell_tick / narrow[i].density))) },
  }, null, 1));
}
if (require.main === module) main().catch((e) => { console.error(e); process.exit(1); });
module.exports = { NARROW, MIDDLE, measures, predictions, predictionsC, modelC, stat };
