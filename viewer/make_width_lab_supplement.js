/* make_width_lab_supplement.js: unregistered additions to the width laboratory, asked for by its reviewers.
 *
 * 1. Two other ways to read a peak-normalised flow off the stored row sums, neither using the fitted quadratic:
 *      Q_centre  from the mean speed of the two centre rows,
 *      Q_flow    from the mean speed over all fluid rows,
 *    each scaled so that a no-slip parabola gives exactly 1 / nu, like the registered Q.
 * 2. B's standard error with its two parts fully correlated (the worst case) instead of independent.
 * 3. A collision-distance estimate: in a short run of each width (one seed), the share of fluid-row particles that
 *    sit in a cell whose state the collide stage changes, per tick. A particle moves one cell per tick, so the mean
 *    distance between such collisions is about 1 / share cells. This is a bulk estimate from collision counts, a
 *    stand-in for the mean free path: no particle is followed, bounces off the walls and turns by the force are not
 *    counted, and the distance over which momentum relaxes (what viscosity depends on) need not be the same length.
 *
 * Usage: node viewer/make_width_lab_supplement.js REFERENCE.json LAB.json [ROWS16.json ROWS20.json]
 */
"use strict";
const fs = require("fs");
const path = require("path");
const L = require(path.join(__dirname, "stledger.js"));
const R = require("./make_channel_reference.js");
const W = require("./make_width_lab.js");
const ROW = Math.sqrt(3) / 2, MFP = { blocks: 2500, warm: 500 };

/** Q_centre and Q_flow of one seed record. For the no-slip shape u_i = A (i + 1/2)(n - 1/2 - i) the centre rows
 * give A (n^2 - 1) / 4 and the mean over rows A (2 n^2 + 1) / 12; both are computed numerically below. */
function alternatives(s) {
  const n = s.row_mass.length, u = s.row_px2.map((p, i) => p / 2 / s.row_mass[i]);
  const shape = u.map((_, i) => (i + 0.5) * (n - 0.5 - i)), peak = (n / 2) ** 2;
  const centre = (u[n / 2 - 1] + u[n / 2]) / 2, shapeCentre = (shape[n / 2 - 1] + shape[n / 2]) / 2;
  const mean = u.reduce((a, b) => a + b, 0) / n, shapeMean = shape.reduce((a, b) => a + b, 0) / n;
  const k = 8 * s.density / (s.force_per_cell_tick * (n * ROW) ** 2);
  return { Q_centre: k * centre * peak / shapeCentre, Q_flow: k * mean * peak / shapeMean };
}

/** Share of fluid-row particles that collide per tick, and the mean free path 1 / share, in a short run. */
function meanFreePath(rows) {
  const ch = { ...R.WIDE, h: rows + 2 }, seed = L.blake2b256("st-explorer", L.ascii(R.SEEDS[0]));
  const walls = []; for (const r of [0, ch.h - 1]) for (let q = 0; q < ch.w; q++) walls.push([q, r]);
  let world = L.startForcedChain(seed, ch.w, ch.h, ch.a, ch.d, ch.k, ch.threshold, walls).worlds[0];
  let all = 0, hit = 0;
  for (let t = 0; t < MFP.blocks; t++) {
    if (t >= MFP.warm) for (let r = 1; r <= rows; r++) for (let q = 0; q < ch.w; q++) {
      const s = world.cells[r * ch.w + q], m = L.MASS[s];
      all += m;
      if (L.collide(s, 0) !== s || L.collide(s, 1) !== s) hit += m; // head-on pair (either tie bit turns it) or symmetric triple
    }
    world = L.forcedStep(world, seed, t, ch.k, ch.threshold).next;
  }
  const share = hit / all, mfp = 1 / share;
  return { rows, ticks: MFP.blocks - MFP.warm, particles: all, colliding: hit, share, mean_free_path_cells: mfp, knudsen: mfp / (rows * ROW) };
}

function main() {
  const [refF, labF, ...more] = process.argv.slice(2);
  const ref = JSON.parse(fs.readFileSync(refF, "utf8")), lab = JSON.parse(fs.readFileSync(labF, "utf8"));
  const sets = { 12: lab.narrow, 24: lab.wide.map((s, i) => ({ ...s, row_mass: ref.seeds[i].row_mass, row_px2: ref.seeds[i].row_px2 })) };
  for (const f of more) { const d = JSON.parse(fs.readFileSync(f, "utf8")); sets[d.channel.h - 2] = d.seeds; }
  const alt = {};
  for (const n of Object.keys(sets)) {
    const a = sets[n].map(alternatives);
    alt[n] = { Q: W.stat(sets[n].map((s) => s.Q)), Q_centre: W.stat(a.map((x) => x.Q_centre)), Q_flow: W.stat(a.map((x) => x.Q_flow)) };
  }
  // B at 12 rows with slip and viscosity errors fully correlated: relative errors add instead of adding in quadrature.
  const B = lab.summary.predictions.B, s = ref.spread.slip_rows, nu = ref.spread.nu_curvature;
  const worst = (pb) => pb.Q * (4 * (s.sd / 2) / pb.effective_rows + (nu.sd / 2) / nu.mean);
  const seWorst = worst(B), qn = lab.summary.narrow.Q;
  // The same for B at the stage 2 widths (the registered verdicts stand whatever this shows).
  const stage2 = {};
  for (const f of more) { const d = JSON.parse(fs.readFileSync(f, "utf8")), pb = d.predictions.B, se = worst(pb);
    stage2[d.channel.h - 2] = { se, z: (d.Q.mean - pb.Q) / Math.hypot(d.Q.se, se), z_registered: d.verdict.B.z }; }
  console.log(JSON.stringify({
    note: "Unregistered. See viewer/make_width_lab_supplement.js.",
    alternatives: alt,
    B_worst_case: { se: seWorst, z: (qn.mean - B.Q) / Math.hypot(qn.se, seWorst), z_registered: lab.summary.B.z, stage2 },
    mean_free_path: Object.keys(sets).map(Number).sort((a, b) => a - b).map(meanFreePath),
  }, null, 1));
}
if (require.main === module) main();
module.exports = { alternatives, meanFreePath };
