// Node check: the JavaScript ledger reproduces the Python golden vectors bit for bit.
// Usage: node viewer/check_golden.js tests/golden  (prints JSON; exit 1 on any mismatch)
"use strict";
const fs = require("fs");
const path = require("path");
const L = require("./stledger.js");
const dir = process.argv[2] || path.join(__dirname, "..", "tests", "golden");
const out = { checks: 0, failures: [] };
function check(name, got, want) { out.checks++; if (got !== want) out.failures.push({ name, got, want }); }

// RFC 7693 Appendix A style self-test: BLAKE2b-256 with empty personalisation of "abc".
check("blake2b256(abc)", L.hex(L.blake2b256("", L.ascii("abc"))),
  "bddd813c634239723171ef3fee98579b94964e3bb1cb3e427262c8c068d52319");

const g = JSON.parse(fs.readFileSync(path.join(dir, "ledger_v0_2.json")));
{
  const seed = L.fromHex(g.seed);
  const c = L.startChain(seed, g.width, g.height, g.a, g.d, g.obstacles);
  check("v0.2 genesis root", L.hex(c.blocks[0].stateRoot), g.genesis_root);
  for (let t = 0; t < 10; t++) L.advance(c);
  check("v0.2 root after 10", L.hex(c.blocks[10].stateRoot), g.root_after_10);
  check("v0.2 block hash 10", L.hex(L.blockHash(c.blocks[10])), g.block_hash_10);
  for (let t = 0; t < 10; t++) {
    const r = L.validate(c.worlds[t], c.blocks[t], c.blocks[t + 1], seed);
    check("v0.2 validate " + (t + 1), r.ok, true);
  }
}
const x = JSON.parse(fs.readFileSync(path.join(dir, "xmachine_1000.json")));
{
  const seed = L.blake2b256(x.seed_person, L.ascii(x.seed_data));
  const c = L.startChain(seed, x.box[0], x.box[1], x.a, x.d, x.obstacles);
  const want = x.block_hashes;
  const last = Math.max(...Object.keys(want).map(Number));
  for (let t = 1; t <= last; t++) {
    L.advance(c);
    if (want[String(t)]) check("xmachine block " + t, L.hex(L.blockHash(c.blocks[t])), want[String(t)]);
    c.worlds[t - 1] = null; // keep memory flat over 1,000 blocks
  }
}
// Ruleset 3 (forced ledger): genesis commitment, genesis hash, block 12 hash, firings and all 181 header bytes.
const f = JSON.parse(fs.readFileSync(path.join(dir, "forced_v0_1.json")));
{
  const seed = L.fromHex(f.seed);
  const walls = [];
  for (const r of [0, f.height - 1]) for (let q = 0; q < f.width; q++) walls.push([q, r]);
  const c = L.startForcedChain(seed, f.width, f.height, f.a, f.d, f.k, f.threshold, walls);
  check("forced genesis params", L.hex(c.blocks[0].parentHash), f.genesis_params);
  check("forced genesis block hash", L.hex(L.blockHash(c.blocks[0])), f.genesis_block_hash);
  for (let t = 0; t < 12; t++) L.advanceForced(c);
  check("forced block hash 12", L.hex(L.blockHash(c.blocks[12])), f.block_hash_12);
  check("forced firings 12", c.blocks[12].forceFirings, f.force_firings_12);
  check("forced header 12", L.hex(L.encodeBlock(c.blocks[12])), f.header_12);
  const key = L.forceKey(L.fromHex(f.prf.seed));
  check("forced prf key", key.toString(), f.prf.key);
  for (const d of f.prf.draws) check("forced prf draw t=" + d.t, L.forceDraw(key, BigInt(d.t), BigInt(d.q), BigInt(d.r)), d.draw);
  for (let t = 0; t < 12; t++) check("forced validate " + (t + 1), L.validateForced(c.worlds[t], c.blocks[t], c.blocks[t + 1], seed).ok, true);
}
{
  // Obstacle lists that encode to whole 128-byte BLAKE2b blocks (the fault found in the Go implementation).
  const b = JSON.parse(fs.readFileSync(path.join(dir, "obstacle_block_boundary.json")));
  for (const k of b.cases) {
    const c = L.startChain(L.fromHex(b.seed), b.width, b.height, b.a, b.d, k.obstacles);
    check("boundary genesis " + k.obstacle_bytes, L.hex(L.blockHash(c.blocks[0])), k.genesis_block_hash);
    for (let t = 0; t < 3; t++) L.advance(c);
    check("boundary block 3 " + k.obstacle_bytes, L.hex(L.blockHash(c.blocks[3])), k.block_hash_3);
  }
}
console.log(JSON.stringify(out));
process.exit(out.failures.length ? 1 : 0);
