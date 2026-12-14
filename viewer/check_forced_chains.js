/* check_forced_chains.js: the JavaScript ledger rebuilds the published forced channel chains from their
 * parameters alone and compares what it gets with the published identities.
 *
 * runs/2026-12-12_forced_channel_chain.json publishes four 5,136-block Poiseuille chains (ruleset 3) built by the
 * Python engines. The C and Go ledgers already rebuild them (experiments/forced_chain_c_replication.py,
 * tests/test_go_impl.py). This script does the same with viewer/stledger.js, the ledger the browser explorer runs:
 * it is handed only seed, box, density, walls, force direction and threshold, computes every block itself, and the
 * tip hash, cumulative firings, force impulse and obstacle impulse at the terminal height must equal the published
 * ones. The tip hash binds every earlier header back to the genesis commitment. Every 16th block and the last one
 * are also handed to the JavaScript validator (validateForced), honest and with one firing added.
 *
 * The four identities are pinned below as well, so an emptied or edited manifest cannot make this pass.
 * Equal tip hashes are cross-implementation reproducibility for these workloads, not new evidence about physics.
 *
 * Usage: node viewer/check_forced_chains.js runs/2026-12-12_forced_channel_chain.json [--quick]
 *   --quick     only the first chain, and only its first 300 blocks (tests/test_js_viewer.py compares that block's
 *               hash with the Python reference)
 *   --only N    only chain N (0..3) of the manifest, in this process
 * Without --only or --quick the four chains run as four child processes side by side (about 5 minutes each).
 * Prints one JSON object; exit status 0 only if every identity matches.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const L = require(path.join(__dirname, "stledger.js"));

const PUBLISHED = {
  ["61".repeat(32)]: "a1bf0b9a272391dde8a9e5820dba1c1300c767129f0ef37f0628f1189aab00d5",
  ["62".repeat(32)]: "0aceed09d22baa1b491528b3c0b84f3da5a88cadc3613505616478f7d217ce68",
  ["63".repeat(32)]: "0b37979fbdb028fdef12732b225879de0761ad1cd04557719068fa773fd59aba",
  ["64".repeat(32)]: "b727760c4839de4f0f1850ebf2bdc3c2716f340a6de9b57b319bf669f183798d",
};
const TERMINAL_HEIGHT = 5135;
const QUICK_HEIGHT = 300;
const VALIDATE_EVERY = 16;
const CHILD_TIMEOUT_MS = 45 * 60 * 1000; // a hung child is killed and counted as a failure

/** Build `ticks` blocks without keeping the worlds (startForcedChain keeps every world; 5,136 of them are not needed). */
function build(r, ticks) {
  const seed = L.fromHex(r.seed_hex);
  const walls = [];
  for (const row of [0, r.H + 1]) for (let q = 0; q < r.W; q++) walls.push([q, row]);
  const c = L.startForcedChain(seed, r.W, r.H + 2, r.a, r.d, r.k, r.threshold, walls);
  let world = c.worlds[0], block = c.blocks[0];
  const genesis = L.hex(block.parentHash);
  // Every VALIDATE_EVERY-th block (and the last) also goes through the JavaScript validator, which recomputes the
  // transition from the parent state: it must accept the block, and reject a copy that claims one more firing.
  let validated = 0;
  const problems = [];
  for (let t = 0; t < ticks; t++) {
    const s = L.forcedStep(world, seed, t, r.k, r.threshold);
    const next = L.forcedBlockFor(s.next, block, s.impulse, s.fired, r.k, r.threshold);
    if ((t + 1) % VALIDATE_EVERY === 0 || t === ticks - 1) {
      const v = L.validateForced(world, block, next, seed);
      const f = L.validateForced(world, block, { ...next, forceFirings: next.forceFirings + 1 }, seed);
      if (!v.ok) problems.push(`block ${t + 1}: validator rejected an honest block (${v.why})`);
      if (f.ok || f.why !== "force firing count does not match the recomputation") problems.push(`block ${t + 1}: validator did not reject a forged firing count (${f.why})`);
      validated++;
    }
    block = next;
    world = s.next;
  }
  return { block, genesis, validated, problems };
}

function main() {
  const args = process.argv.slice(2);
  const quick = args.includes("--quick");
  const oi = args.indexOf("--only");
  const only = oi < 0 ? null : Number(args[oi + 1]);
  const file = args.find((a, i) => !a.startsWith("--") && (oi < 0 || i !== oi + 1));
  if (only !== null && !(Number.isInteger(only) && only >= 0 && only < 4)) { console.error("--only takes 0..3"); process.exit(2); }
  if (!file) { console.error("usage: node check_forced_chains.js <manifest.json> [--quick]"); process.exit(2); }
  const pub = JSON.parse(fs.readFileSync(file, "utf8"));
  const failures = [], rows = [];
  const listed = Object.fromEntries(pub.runs.map((r) => [r.seed_hex, r.tip_hash]));
  if (pub.runs.length !== 4 || JSON.stringify(Object.entries(listed).sort()) !== JSON.stringify(Object.entries(PUBLISHED).sort()) ||
      pub.runs.some((r) => r.terminal_height !== TERMINAL_HEIGHT || r.blocks !== TERMINAL_HEIGHT + 1)) {
    failures.push("the manifest does not hold exactly the four published chain identities");
  } else if (!quick && only === null) {
    // Four chains, four processes. A child that crashes or prints nothing counts as a failure, never as a pass.
    const { spawn } = require("child_process");
    const kids = pub.runs.map((r, i) => new Promise((resolve) => {
      let out = "";
      const k = spawn(process.execPath, [__filename, file, "--only", String(i)], { stdio: ["ignore", "pipe", "inherit"], timeout: CHILD_TIMEOUT_MS });
      k.stdout.on("data", (d) => { out += d; });
      k.on("close", (code) => {
        let res = null;
        try { res = JSON.parse(out); } catch (e) { /* reported below */ }
        if (!res || res.chains.length !== 1) resolve({ rows: [], failures: [`seed ${r.seed}: child process gave no result (exit ${code})`] });
        else resolve({ rows: res.chains, failures: code === 0 ? res.failures : res.failures.concat(res.failures.length ? [] : [`seed ${r.seed}: child exit ${code}`]) });
      });
    }));
    Promise.all(kids).then((rs) => {
      for (const r of rs) { rows.push(...r.rows); failures.push(...r.failures); }
      if (rows.length !== 4 && !failures.length) failures.push("fewer than four chains were rebuilt");
      console.log(JSON.stringify({ mode: "full", node: process.version, chains: rows, failures }));
      process.exit(failures.length ? 1 : 0);
    });
    return;
  } else {
    for (const r of quick ? pub.runs.slice(0, 1) : [pub.runs[only]]) {
      const t0 = Date.now();
      const { block: b, genesis, validated, problems } = build(r, quick ? QUICK_HEIGHT : r.terminal_height);
      failures.push(...problems.map((x) => `seed ${r.seed}: ${x}`));
      const row = { seed: r.seed, height: b.height, tip_hash: L.hex(L.blockHash(b)), genesis_params: genesis,
        firings: b.forceFirings, force_impulse: b.forceImpulse, obstacle_impulse: b.impulse, blocks_validated: validated, seconds: (Date.now() - t0) / 1000 };
      rows.push(row);
      if (genesis !== r.genesis_params) failures.push(`seed ${r.seed}: genesis commitment differs`);
      if (quick) continue; // the caller compares the block-300 hash with the Python reference
      const same = b.height === r.terminal_height && row.tip_hash === r.tip_hash && b.forceFirings === r.firings &&
        JSON.stringify(b.forceImpulse) === JSON.stringify(r.force_impulse) && JSON.stringify(b.impulse) === JSON.stringify(r.obstacle_impulse);
      if (!same) failures.push(`seed ${r.seed}: tip differs from the published identity`);
    }
  }
  console.log(JSON.stringify({ mode: quick ? "quick" : "one chain", node: process.version, chains: rows, failures }));
  process.exit(failures.length ? 1 : 0);
}
main();
