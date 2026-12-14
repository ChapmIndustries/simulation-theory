/* make_channel_reference.js: the long run behind explorer lesson 7 ("Driven flow").
 *
 * The explorer's driven channel (48 x 26, walls on rows 0 and 25, force along e1 with chance 2^24 / 2^32) is too
 * small and too slow in a browser to show a smooth flow profile in a few hundred blocks. This script runs exactly
 * that world, with viewer/stledger.js (the ledger the page itself runs), for 20,000 blocks, and records
 *   - the block hash at height 200 and at the tip, so the page can show that its own chain is the start of this run;
 *   - per fluid row, the integer sums of mass and of twice the momentum along the channel (2 p1 + p2) over every
 *     block after a warm-up, from which the page draws the reference profile;
 *   - the cumulative force firings and wall impulse at the tip.
 * Three further seeds give the seed-to-seed spread. For each seed it also reports the centre speed predicted with
 * no fitted number (textbook no-slip walls) and a free quadratic fit (curvature and where the speed reaches zero).
 *
 * Usage: node viewer/make_channel_reference.js            four seeds side by side, prints the reference JSON
 *        node viewer/make_channel_reference.js --quick    the 600-block record only (a few seconds; used by tests)
 *        node viewer/make_channel_reference.js --one SEEDTEXT BLOCKS WARM   one record
 * The output is stored as runs/2026-12-13_explorer_channel_reference.json; the "page" object of it is embedded in
 * viewer/explorer.html (tests/test_js_viewer.py checks that the two are equal and re-derives the quick record with
 * both the JavaScript and the Python ledger).
 */
"use strict";
const path = require("path");
const { spawn } = require("child_process");
const L = require(path.join(__dirname, "stledger.js"));

const WIDE = { w: 48, h: 26, a: 1, d: 4, k: 0, threshold: 1 << 24 };
const CHANNEL = WIDE;
const SEEDS = ["hello universe", "hello universe 2", "hello universe 3", "hello universe 4"];
const FULL = { blocks: 20000, warm: 500 };
const QUICK = { blocks: 600, warm: 300 };

function record(seedText, blocks, warm, CHANNEL = WIDE) {
  const seed = L.blake2b256("st-explorer", L.ascii(seedText));
  const walls = [];
  for (const r of [0, CHANNEL.h - 1]) for (let q = 0; q < CHANNEL.w; q++) walls.push([q, r]);
  const c = L.startForcedChain(seed, CHANNEL.w, CHANNEL.h, CHANNEL.a, CHANNEL.d, CHANNEL.k, CHANNEL.threshold, walls);
  let world = c.worlds[0], block = c.blocks[0];
  const rows = CHANNEL.h - 2;
  const mass = new Array(rows).fill(0), px2 = new Array(rows).fill(0);
  let hash200 = null, firingsAtWarm = 0;
  for (let t = 0; t < blocks; t++) {
    const s = L.forcedStep(world, seed, t, CHANNEL.k, CHANNEL.threshold);
    block = L.forcedBlockFor(s.next, block, s.impulse, s.fired, CHANNEL.k, CHANNEL.threshold);
    world = s.next;
    if (block.height === 200) hash200 = L.hex(L.blockHash(block));
    if (block.height === warm) firingsAtWarm = block.forceFirings;
    if (block.height > warm) {
      for (let r = 1; r <= rows; r++) for (let q = 0; q < CHANNEL.w; q++) {
        const b = world.cells[r * CHANNEL.w + q];
        mass[r - 1] += L.MASS[b]; px2[r - 1] += 2 * L.P1[b] + L.P2[b];
      }
    }
  }
  return {
    seed_text: seedText, blocks, warm, counted: blocks - warm, hash200, tip_hash: L.hex(L.blockHash(block)),
    total_mass: block.mass, firings: block.forceFirings, firings_after_warm: block.forceFirings - firingsAtWarm,
    force_impulse: block.forceImpulse, wall_impulse: block.impulse, row_mass: mass, row_px2: px2,
  };
}

/** Centre speed of the one-number parabola the page fits: u = A (i + 1/2)(rows - 1/2 - i), i = 0 .. rows - 1. */
function fitted(rec) {
  const n = rec.row_mass.length, u = rec.row_px2.map((p, i) => p / 2 / rec.row_mass[i]);
  const shape = u.map((_, i) => (i + 0.5) * (n - 0.5 - i));
  const A = shape.reduce((s, x, i) => s + x * u[i], 0) / shape.reduce((s, x) => s + x * x, 0);
  return { centre_fit: A * (n / 2) ** 2, centre_rows: (u[n / 2 - 1] + u[n / 2]) / 2 };
}

/** Particles per fluid cell, averaged over the counted blocks. Not total_mass / cells: the header's total mass also
 * counts the particles that are inside the wall rows for one tick while they bounce (about 2.7% of them here). */
function fluidDensity(rec) {
  return rec.row_mass.reduce((a, b) => a + b, 0) / (rec.row_mass.length * WIDE.w * rec.counted);
}

/** Least-squares quadratic u = c0 + c1 i + c2 i^2 through the row speeds (three free numbers, walls not assumed).
 * From it: the viscosity implied by the curvature, nu = F (3/4) / (2 rho |c2|) (row spacing sqrt(3)/2), and where
 * the curve reaches zero, in rows beyond each wall row (wall rows sit at i = -1 and i = n). */
function quadFit(u) {
  const n = u.length, m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], v = [0, 0, 0];
  for (let i = 0; i < n; i++) { const x = [1, i, i * i]; for (let a = 0; a < 3; a++) { v[a] += x[a] * u[i]; for (let b = 0; b < 3; b++) m[a][b] += x[a] * x[b]; } }
  for (let a = 0; a < 3; a++) { // Gauss-Jordan on the 3 x 3 normal equations
    const d = m[a][a]; for (let b = 0; b < 3; b++) m[a][b] /= d; v[a] /= d;
    for (let r = 0; r < 3; r++) if (r !== a) { const f = m[r][a]; for (let b = 0; b < 3; b++) m[r][b] -= f * m[a][b]; v[r] -= f * v[a]; }
  }
  return v;
}
function freeFit(rec) {
  const n = rec.row_mass.length, u = rec.row_px2.map((p, i) => p / 2 / rec.row_mass[i]);
  const [c0, c1, c2] = quadFit(u), cells = n * CHANNEL.w;
  const F = 2 * rec.firings_after_warm / (cells * rec.counted), rho = fluidDensity(rec);
  const disc = Math.sqrt(c1 * c1 - 4 * c2 * c0), lo = (-c1 + disc) / (2 * c2), hi = (-c1 - disc) / (2 * c2);
  return { nu_curvature: F * 0.75 / (2 * rho * -c2), slip_rows: [-1 - lo, hi - n], centre_quad: c0 - c1 * c1 / (4 * c2) };
}

/** Centre speed predicted with no fitted number: F W^2 / (8 nu rho), W = rows * sqrt(3)/2 (walls half a row
 * spacing outside the first and last fluid rows), F and rho (fluid rows only) from the run's own integer counts, nu given. */
function predicted(rec, nu) {
  const n = rec.row_mass.length, cells = n * CHANNEL.w;
  const F = 2 * rec.firings_after_warm / (cells * rec.counted);
  const rho = fluidDensity(rec);
  const W = n * Math.sqrt(3) / 2;
  return { force_per_cell_tick: F, density: rho, width: W, nu, centre_predicted: F * W * W / (8 * nu * rho) };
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
  if (args[0] === "--one") { console.log(JSON.stringify(record(args[1], Number(args[2]), Number(args[3])))); return; }
  const quick = record(SEEDS[0], QUICK.blocks, QUICK.warm);
  if (args.includes("--quick")) { console.log(JSON.stringify({ quick })); return; }
  const NU = 0.6801; // measured in the registered 32-row channel runs (runs/2026-12-12_fhp_poiseuille.md)
  const recs = await Promise.all(SEEDS.map((s) => child(["--one", s, String(FULL.blocks), String(FULL.warm)])));
  const seeds = recs.map((r) => ({ seed_text: r.seed_text, tip_hash: r.tip_hash, firings: r.firings, firings_after_warm: r.firings_after_warm,
    counted: r.counted, total_mass: r.total_mass, row_mass: r.row_mass, row_px2: r.row_px2, ...fitted(r), ...freeFit(r), ...predicted(r, NU) }));
  const stat = (xs) => { // mean and sample standard deviation over the seeds
    const mean = xs.reduce((a, b) => a + b, 0) / xs.length;
    return { mean, sd: Math.sqrt(xs.reduce((a, b) => a + (b - mean) ** 2, 0) / (xs.length - 1)), n: xs.length };
  };
  console.log(JSON.stringify({
    channel: CHANNEL, nu_used: NU, page: recs[0], quick, seeds,
    spread: {
      centre_over_predicted: stat(seeds.map((s) => s.centre_quad / s.centre_predicted)),
      nu_curvature: stat(seeds.map((s) => s.nu_curvature)),
      slip_rows: stat(seeds.map((s) => (s.slip_rows[0] + s.slip_rows[1]) / 2)),
    },
  }, null, 1));
}
if (require.main === module) main().catch((e) => { console.error(e); process.exit(1); });
module.exports = { WIDE, SEEDS, record, quadFit, freeFit, predicted, fluidDensity };
