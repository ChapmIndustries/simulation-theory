/* stledger.js: the Simulation Theory ledger in plain JavaScript, for the browser explorer.
 *
 * A third implementation of SPEC_CoreLedger, rulesets 1 and 3 (Python reference in src/simtheory/ledger.py
 * and forced_ledger.py, C in impl/c/stledger.c). It must produce the same state roots and block hashes
 * bit for bit; tests/test_js_viewer.py checks that against tests/golden/ under Node.
 * No dependencies. Integers only: cell bytes, counts, and BLAKE2b on 32-bit word pairs.
 */
(function (root) {
  "use strict";

  // ---------------------------------------------------------------- BLAKE2b (RFC 7693)
  // 64-bit words are stored as (low, high) pairs of uint32 in a Uint32Array.
  const IV = new Uint32Array([
    0xf3bcc908, 0x6a09e667, 0x84caa73b, 0xbb67ae85, 0xfe94f82b, 0x3c6ef372, 0x5f1d36f1, 0xa54ff53a,
    0xade682d1, 0x510e527f, 0x2b3e6c1f, 0x9b05688c, 0xfb41bd6b, 0x1f83d9ab, 0x137e2179, 0x5be0cd19,
  ]);
  const SIGMA = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    [14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3],
    [11, 8, 12, 0, 5, 2, 15, 13, 10, 14, 3, 6, 7, 1, 9, 4],
    [7, 9, 3, 1, 13, 12, 11, 14, 2, 6, 5, 10, 4, 0, 15, 8],
    [9, 0, 5, 7, 2, 4, 10, 15, 14, 1, 11, 12, 6, 8, 3, 13],
    [2, 12, 6, 10, 0, 11, 8, 3, 4, 13, 7, 5, 15, 14, 1, 9],
    [12, 5, 1, 15, 14, 13, 4, 10, 0, 7, 6, 3, 9, 2, 8, 11],
    [13, 11, 7, 14, 12, 1, 3, 9, 5, 0, 15, 4, 8, 6, 2, 10],
    [6, 15, 14, 9, 11, 3, 0, 8, 12, 2, 13, 7, 1, 4, 10, 5],
    [10, 2, 8, 4, 7, 6, 1, 5, 15, 11, 9, 14, 3, 12, 13, 0],
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    [14, 10, 4, 8, 9, 15, 13, 6, 1, 12, 0, 2, 11, 7, 5, 3],
  ];
  const v = new Uint32Array(32);
  const m = new Uint32Array(32);

  function add64(a, b) { // v[a] += v[b]
    const lo = v[a] + v[b];
    let hi = v[a + 1] + v[b + 1];
    if (lo >= 0x100000000) hi++;
    v[a] = lo; v[a + 1] = hi;
  }
  function add64m(a, i) { // v[a] += m[i]
    const lo = v[a] + m[i];
    let hi = v[a + 1] + m[i + 1];
    if (lo >= 0x100000000) hi++;
    v[a] = lo; v[a + 1] = hi;
  }
  function G(a, b, c, d, ix, iy) {
    add64(a, b); add64m(a, ix);
    let xl = v[d] ^ v[a], xh = v[d + 1] ^ v[a + 1];
    v[d] = xh; v[d + 1] = xl; // rotr 32
    add64(c, d);
    xl = v[b] ^ v[c]; xh = v[b + 1] ^ v[c + 1];
    v[b] = (xl >>> 24) ^ (xh << 8); v[b + 1] = (xh >>> 24) ^ (xl << 8); // rotr 24
    add64(a, b); add64m(a, iy);
    xl = v[d] ^ v[a]; xh = v[d + 1] ^ v[a + 1];
    v[d] = (xl >>> 16) ^ (xh << 16); v[d + 1] = (xh >>> 16) ^ (xl << 16); // rotr 16
    add64(c, d);
    xl = v[b] ^ v[c]; xh = v[b + 1] ^ v[c + 1];
    v[b] = (xh >>> 31) ^ (xl << 1); v[b + 1] = (xl >>> 31) ^ (xh << 1); // rotr 63
  }
  function compress(h, block, t, last) {
    for (let i = 0; i < 16; i++) { v[i] = h[i]; v[i + 16] = IV[i]; }
    v[24] ^= t; v[25] ^= t / 0x100000000; // byte counter (messages here are far below 2^53)
    if (last) { v[28] = ~v[28]; v[29] = ~v[29]; }
    for (let i = 0; i < 32; i++) {
      m[i] = block[4 * i] | (block[4 * i + 1] << 8) | (block[4 * i + 2] << 16) | (block[4 * i + 3] << 24);
    }
    for (let r = 0; r < 12; r++) {
      const s = SIGMA[r];
      G(0, 8, 16, 24, s[0] * 2, s[1] * 2);
      G(2, 10, 18, 26, s[2] * 2, s[3] * 2);
      G(4, 12, 20, 28, s[4] * 2, s[5] * 2);
      G(6, 14, 22, 30, s[6] * 2, s[7] * 2);
      G(0, 10, 20, 30, s[8] * 2, s[9] * 2);
      G(2, 12, 22, 24, s[10] * 2, s[11] * 2);
      G(4, 14, 16, 26, s[12] * 2, s[13] * 2);
      G(6, 8, 18, 28, s[14] * 2, s[15] * 2);
    }
    for (let i = 0; i < 16; i++) h[i] ^= v[i] ^ v[i + 16];
  }
  const PERSON_CACHE = new Map();
  function personWords(person) {
    let w = PERSON_CACHE.get(person);
    if (w) return w;
    if (person.length > 16 || !/^[\x00-\x7f]*$/.test(person)) throw new RangeError("personalisation must be ASCII, at most 16 bytes");
    const p = new Uint8Array(16);
    for (let i = 0; i < person.length; i++) p[i] = person.charCodeAt(i);
    w = new Uint32Array(4);
    for (let i = 0; i < 4; i++) w[i] = p[4 * i] | (p[4 * i + 1] << 8) | (p[4 * i + 2] << 16) | (p[4 * i + 3] << 24);
    PERSON_CACHE.set(person, w);
    return w;
  }
  const blk = new Uint8Array(128);
  /** BLAKE2b-256 with a personalisation string (ASCII, at most 16 bytes), no key, no salt. */
  function blake2b256(person, data) { return blake2b(person, data, 32); }
  /** BLAKE2b with an outlen-byte digest (1..64). The digest length enters the initial state, so an 8-byte
   * digest is NOT the first 8 bytes of a longer one. */
  function blake2b(person, data, outlen) {
    if (!Number.isInteger(outlen) || outlen < 1 || outlen > 64) throw new RangeError("digest length must be 1..64");
    const h = new Uint32Array(IV);
    h[0] ^= 0x01010000 ^ outlen; // digest length, key 0, fanout 1, depth 1
    const pw = personWords(person);
    h[12] ^= pw[0]; h[13] ^= pw[1]; h[14] ^= pw[2]; h[15] ^= pw[3];
    const n = data.length;
    let off = 0;
    while (n - off > 128) {
      blk.set(data.subarray(off, off + 128));
      off += 128;
      compress(h, blk, off, false);
    }
    blk.fill(0);
    blk.set(data.subarray(off));
    compress(h, blk, n, true);
    const out = new Uint8Array(outlen);
    for (let i = 0; i < outlen; i++) out[i] = h[i >> 2] >>> (8 * (i & 3));
    return out;
  }

  // ---------------------------------------------------------------- byte helpers
  function cat(...parts) {
    let n = 0;
    for (const p of parts) n += p.length;
    const out = new Uint8Array(n);
    let o = 0;
    for (const p of parts) { out.set(p, o); o += p.length; }
    return out;
  }
  function u32(x) {
    if (!Number.isInteger(x) || x < 0 || x > 0xffffffff) throw new RangeError("u32 out of range: " + x);
    return new Uint8Array([x & 255, (x >>> 8) & 255, (x >>> 16) & 255, (x >>> 24) & 255]); }
  function i64(x) { // little-endian two's complement of a safe integer
    if (!Number.isSafeInteger(x)) throw new RangeError("not a safe integer: " + x);
    const out = new Uint8Array(8);
    if (x >= -0x80000000 && x <= 0xffffffff && Number.isInteger(x)) { // fast path: one 32-bit word + sign fill
      const lo = x >>> 0, fill = x < 0 ? 255 : 0;
      out[0] = lo & 255; out[1] = (lo >>> 8) & 255; out[2] = (lo >>> 16) & 255; out[3] = lo >>> 24;
      out[4] = out[5] = out[6] = out[7] = fill;
      return out;
    }
    let b = BigInt.asUintN(64, BigInt(x));
    for (let i = 0; i < 8; i++) { out[i] = Number(b & 255n); b >>= 8n; }
    return out;
  }
  function u64(x) { // unsigned: a negative value is an error, not a two's-complement pattern
    if (!Number.isSafeInteger(x) || x < 0) throw new RangeError("u64 out of range: " + x);
    return i64(x);
  }
  function hex(b) { let s = ""; for (const x of b) s += x.toString(16).padStart(2, "0"); return s; }
  function fromHex(s) { const o = new Uint8Array(s.length / 2); for (let i = 0; i < o.length; i++) o[i] = parseInt(s.substr(2 * i, 2), 16); return o; }
  function ascii(s) { return Uint8Array.from(s, (c) => c.charCodeAt(0)); }
  function eq(a, b) { if (a.length !== b.length) return false; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false; return true; }

  // ---------------------------------------------------------------- FHP-I contract
  const OFFSETS = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]];
  const CHANNEL_MASK = 0x3f, OBSTACLE = 0x40;
  function rot(ch, k) { k = ((k % 6) + 6) % 6; return ((ch << k) | (ch >> (6 - k))) & CHANNEL_MASK; }
  const TABLE = [];
  for (let s = 0; s < 64; s++) {
    let o0 = s, o1 = s;
    for (let i = 0; i < 3; i++) {
      const pair = (1 << i) | (1 << (i + 3));
      if (s === pair) { o1 = rot(pair, 1); o0 = rot(pair, -1); }
    }
    if (s === 0b010101) o0 = o1 = 0b101010;
    else if (s === 0b101010) o0 = o1 = 0b010101;
    TABLE.push([o0, o1]);
  }
  const MASS = new Int32Array(256), P1 = new Int32Array(256), P2 = new Int32Array(256);
  for (let s = 0; s < 256; s++) {
    for (let i = 0; i < 6; i++) if ((s >> i) & 1) { MASS[s]++; P1[s] += OFFSETS[i][0]; P2[s] += OFFSETS[i][1]; }
  }
  function collide(state, bit) {
    const ch = state & CHANNEL_MASK;
    if (state & OBSTACLE) return OBSTACLE | rot(ch, 3);
    return TABLE[ch][bit];
  }

  // ---------------------------------------------------------------- ledger
  const PREFIX_RAND = new Uint8Array(32 + 8 + 16);
  /** Callers must pass a 32-byte seed; step, validate and coneReplay check it once per call. */
  function tieBit(seed, tick, q, r) {
    PREFIX_RAND.set(seed, 0); PREFIX_RAND.set(u64(tick), 32); PREFIX_RAND.set(i64(q), 40); PREFIX_RAND.set(i64(r), 48);
    return blake2b256("st-rand", PREFIX_RAND)[0] & 1;
  }
  function genesisCell(seed, q, r, a, d, obst) {
    if (obst.has(q + "," + r)) return OBSTACLE;
    let s = 0;
    const msg = cat(seed, i64(q), i64(r), new Uint8Array(1));
    for (let i = 0; i < 6; i++) {
      msg[msg.length - 1] = i;
      const hsh = blake2b256("st-genesis", msg);
      let u = 0n;
      for (let k = 7; k >= 0; k--) u = (u << 8n) | BigInt(hsh[k]);
      if (u % BigInt(d) < BigInt(a)) s |= 1 << i;
    }
    return s;
  }
  function obstacleSet(obstacles) { return new Set(obstacles.map(([q, r]) => q + "," + r)); }
  /** Obstacles are a set (as in Python): duplicates removed, sorted by (q, r). */
  function canonObstacles(obstacles) {
    return [...obstacleSet(obstacles)].map((k) => k.split(",").map(Number)).sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  }
  function checkSeed(seed) { if (!(seed instanceof Uint8Array) || seed.length !== 32) throw new Error("seed must be 32 bytes"); }
  /** Genesis inputs as SPEC_CoreLedger v0.3 sections 2 and 6 allow them, the same in Python and C: sides 4..65536,
   * 0 <= a <= d, 0 < d < 2^32, and every obstacle an integer cell INSIDE the box. An obstacle outside the box
   * would change the commitment but not the physics (two parameter hashes, one state), so it is rejected. */
  function checkGenesis(seed, w, h, a, d, obstacles) {
    checkSeed(seed);
    const int = Number.isInteger;
    if (!(int(w) && int(h) && int(a) && int(d) && w >= 4 && h >= 4 && w <= 65536 && h <= 65536 && a >= 0 && a <= d && d > 0 && d <= 0xffffffff)) throw new Error("bad genesis parameters");
    if (!Array.isArray(obstacles)) throw new Error("obstacles must be an array of [q, r]");
    for (const o of obstacles) {
      if (!Array.isArray(o) || o.length !== 2 || !int(o[0]) || !int(o[1]) || o[0] < 0 || o[1] < 0 || o[0] >= w || o[1] >= h) throw new Error("obstacle outside the box");
    }
  }
  function genesisWorld(seed, w, h, a, d, obstacles) {
    checkGenesis(seed, w, h, a, d, obstacles);
    const os = obstacleSet(obstacles);
    const cells = new Uint8Array(w * h);
    for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) cells[r * w + q] = genesisCell(seed, q, r, a, d, os);
    return { width: w, height: h, cells };
  }
  function genesisParamsHash(seed, w, h, a, d, obstacles) {
    checkGenesis(seed, w, h, a, d, obstacles);
    const sorted = canonObstacles(obstacles);
    // One preallocated buffer: spreading a large obstacle list into cat(...) can exceed the engine's argument limit.
    const mask = new Uint8Array(16 * sorted.length);
    sorted.forEach(([q, r], n) => { mask.set(i64(q), 16 * n); mask.set(i64(r), 16 * n + 8); });
    return blake2b256("st-genesis-par", cat(seed, u32(w), u32(h), u32(a), u32(d), blake2b256("st-obstacles", mask)));
  }
  function stateRoot(world) {
    const { width: w, height: h, cells } = world;
    let level = new Array(w * h);
    const leaf = new Uint8Array(17);
    for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) {
      leaf.set(i64(q), 0); leaf.set(i64(r), 8); leaf[16] = cells[r * w + q];
      level[r * w + q] = blake2b256("st-leaf", leaf);
    }
    const node = new Uint8Array(64);
    while (level.length > 1) {
      const nxt = [];
      for (let k = 0; k + 1 < level.length; k += 2) { node.set(level[k], 0); node.set(level[k + 1], 32); nxt.push(blake2b256("st-node", node)); }
      if (level.length % 2) nxt.push(level[level.length - 1]); // promote, never duplicate
      level = nxt;
    }
    return blake2b256("st-root", cat(u32(w), u32(h), level[0]));
  }
  function totals(world) {
    let ms = 0, p1 = 0, p2 = 0;
    for (const s of world.cells) { ms += MASS[s]; p1 += P1[s]; p2 += P2[s]; }
    return [ms, p1, p2];
  }
  /** One tick: collide every cell with its tie bit, then stream to neighbours. */
  function step(world, seed, tick) {
    checkSeed(seed);
    const { width: w, height: h, cells } = world;
    const post = new Uint8Array(w * h);
    let i1 = 0, i2 = 0;
    for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) {
      const s = cells[r * w + q];
      // Lazy tie bits: only the three head-on pair states depend on the bit, so hash only for them.
      const ch = s & CHANNEL_MASK;
      const out = (s & OBSTACLE) || TABLE[ch][0] === TABLE[ch][1] ? collide(s, 0) : collide(s, tieBit(seed, tick, q, r));
      if (s & OBSTACLE) { i1 += P1[s] - P1[out]; i2 += P2[s] - P2[out]; }
      post[r * w + q] = out;
    }
    const nxt = new Uint8Array(w * h);
    for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) {
      let out = cells[r * w + q] & OBSTACLE;
      for (let i = 0; i < 6; i++) {
        const qq = (((q - OFFSETS[i][0]) % w) + w) % w, rr = (((r - OFFSETS[i][1]) % h) + h) % h;
        if ((post[rr * w + qq] >> i) & 1) out |= 1 << i;
      }
      nxt[r * w + q] = out;
    }
    return { post: { width: w, height: h, cells: post }, next: { width: w, height: h, cells: nxt }, impulse: [i1, i2] };
  }
  const ZERO32 = new Uint8Array(32);
  /** Canonical types and ranges of every header field, shared by the encoder and both validators (as Python's
   * Block.check / ForcedBlock.check). Returns null or the first problem. Integers are limited to JavaScript's
   * safe-integer domain |x| < 2^53: a header beyond it, legal on the wire up to 64 bits, is refused, never rounded. */
  function checkBlock(b) {
    for (const f of ["parentHash", "stateRoot", "producer"]) {
      if (!(b[f] instanceof Uint8Array) || b[f].length !== 32) return f + " must be exactly 32 bytes";
    }
    const u64ok = (x) => Number.isSafeInteger(x) && x >= 0, i64ok = Number.isSafeInteger;
    if (!u64ok(b.height) || !u64ok(b.mass) || !(Number.isInteger(b.ruleset) && b.ruleset >= 0 && b.ruleset <= 0xffffffff)) return "malformed header integer";
    for (const f of ["momentum", "impulse"]) {
      if (!Array.isArray(b[f]) || b[f].length !== 2 || !b[f].every(i64ok)) return f + " must be two integers";
    }
    if (b.ruleset !== RULESET_FORCED) return null;
    if (!u64ok(b.forceFirings) || !u64ok(b.forceThreshold)) return "malformed header integer";
    if (!Array.isArray(b.forceImpulse) || b.forceImpulse.length !== 2 || !b.forceImpulse.every(i64ok)) return "forceImpulse must be two integers";
    if (!Number.isInteger(b.forceDir) || b.forceDir < 0 || b.forceDir > 5 || b.forceThreshold > THRESHOLD_MAX) return "force fields out of range";
    return null;
  }
  /** Exact integer sum of header fields (a sum of two safe integers need not be a safe integer). */
  function big(...xs) { let t = 0n; for (const x of xs) t += BigInt(x); return t; }
  /** A collision may not change a fluid cell's particle count or momentum (obstacle cells bounce back). */
  function collisionKeepsInvariants(before, post) {
    for (let k = 0; k < post.cells.length; k++) {
      const a = before.cells[k], o = post.cells[k];
      if (!(a & OBSTACLE) && (MASS[a] !== MASS[o] || P1[a] !== P1[o] || P2[a] !== P2[o])) return false;
    }
    return true;
  }
  /** Header bytes. Refuses a header that is not canonical (throws), as the reference encoder does. */
  function encodeBlock(b) {
    const problem = checkBlock(b);
    if (problem) throw new RangeError("cannot encode header: " + problem);
    const base = cat(b.parentHash, u64(b.height), u32(b.ruleset), b.stateRoot, u64(b.mass),
      i64(b.momentum[0]), i64(b.momentum[1]), i64(b.impulse[0]), i64(b.impulse[1]), b.producer);
    if (b.ruleset !== RULESET_FORCED) return base;
    // Ruleset 3 (SPEC_CoreLedger section 11): the ruleset 1 fields, then the force fields (33 more bytes).
    return cat(base, new Uint8Array([b.forceDir]), u64(b.forceThreshold), u64(b.forceFirings),
      i64(b.forceImpulse[0]), i64(b.forceImpulse[1]));
  }
  function blockHash(b) { return blake2b256("st-block", encodeBlock(b)); }
  function blockFor(world, parent, impulse, genesisParams) {
    const [ms, p1, p2] = totals(world);
    if (parent === null) {
      return { parentHash: genesisParams, height: 0, ruleset: 1, stateRoot: stateRoot(world), mass: ms, momentum: [p1, p2], impulse: [0, 0], producer: ZERO32 };
    }
    return {
      parentHash: blockHash(parent), height: parent.height + 1, ruleset: parent.ruleset, stateRoot: stateRoot(world),
      mass: ms, momentum: [p1, p2], impulse: [parent.impulse[0] + impulse[0], parent.impulse[1] + impulse[1]], producer: ZERO32,
    };
  }
  /** Recompute the transition from the parent; report the first rule a block breaks.
   * Accepts the same well-formed blocks as ledger.validate within JavaScript's safe-integer domain
   * (|x| < 2^53; Python allows full 64-bit fields), given a valid parent state and seed. It checks the conservation rules before the
   * state root (Python checks the root first) so the explorer can name the rule a forgery breaks. */
  function validate(parentWorld, parent, block, seed) {
    checkSeed(seed);
    const problem = checkBlock(block); // field types and ranges exactly as the header encoding allows
    if (problem) return { ok: false, why: problem };
    if (block.ruleset === RULESET_FORCED) return { ok: false, why: "ruleset mismatch" }; // forced chains: validateForced
    if (!eq(block.parentHash, blockHash(parent))) return { ok: false, why: "parent hash mismatch" };
    if (block.height !== parent.height + 1) return { ok: false, why: "height mismatch" };
    if (block.ruleset !== parent.ruleset) return { ok: false, why: "ruleset mismatch" };
    const { post, next, impulse } = step(parentWorld, seed, parent.height);
    if (!collisionKeepsInvariants(parentWorld, post)) return { ok: false, why: "collision broke a cell invariant" };
    if (block.mass !== parent.mass) return { ok: false, why: "mass changed (a token was created or destroyed)" };
    for (const i of [0, 1]) { // exact (BigInt): the sum of two safe integers can leave the safe range
      if (big(parent.momentum[i], parent.impulse[i]) !== big(block.momentum[i], block.impulse[i])) return { ok: false, why: "momentum plus obstacle impulse changed" };
    }
    if (!eq(stateRoot(next), block.stateRoot)) return { ok: false, why: "state root does not match the recomputed transition" };
    const e = blockFor(next, parent, impulse);
    const same = eq(e.parentHash, block.parentHash) && e.height === block.height && e.ruleset === block.ruleset &&
      eq(e.stateRoot, block.stateRoot) && e.mass === block.mass && e.momentum[0] === block.momentum[0] &&
      e.momentum[1] === block.momentum[1] && e.impulse[0] === block.impulse[0] && e.impulse[1] === block.impulse[1];
    if (!same) return { ok: false, why: "header totals do not match the recomputed state" }; // producer is opaque, as in Python
    return { ok: true, why: "valid", world: next };
  }
  /** A chain that keeps every world, so the explorer can rewind and re-validate. */
  function startChain(seed, w, h, a, d, obstacles) {
    checkGenesis(seed, w, h, a, d, obstacles);
    obstacles = canonObstacles(obstacles);
    const world = genesisWorld(seed, w, h, a, d, obstacles);
    const g = genesisParamsHash(seed, w, h, a, d, obstacles);
    return { seed, worlds: [world], blocks: [blockFor(world, null, [0, 0], g)] };
  }
  function advance(chain) {
    const t = chain.blocks.length - 1;
    const { next, impulse } = step(chain.worlds[t], chain.seed, t);
    const b = blockFor(next, chain.blocks[t], impulse);
    chain.worlds.push(next); chain.blocks.push(b);
    return b;
  }
  // ---------------------------------------------------------------- ruleset 3: one constant body force
  // A third implementation of SPEC_CoreLedger section 11 / FORCING v0.1 (Python: forced_ledger.py, C: --forced).
  // 64-bit PRF arithmetic uses BigInt; header integers stay within JavaScript's safe-integer domain.
  const RULESET_FORCED = 3, THRESHOLD_MAX = 0x100000000;
  const M64 = (1n << 64n) - 1n, FM1 = 0xBF58476D1CE4E5B9n, FM2 = 0x94D049BB133111EBn, FG = 0x9E3779B97F4A7C15n;
  /** key = the 8-byte BLAKE2b digest (digest length 8, person "st-forcekey") of the seed, little endian. */
  function forceKey(seed) {
    checkSeed(seed);
    const d = blake2b("st-forcekey", seed, 8);
    let k = 0n;
    for (let i = 7; i >= 0; i--) k = (k << 8n) | BigInt(d[i]);
    return k;
  }
  function mix64(z) {
    z = ((z ^ (z >> 30n)) * FM1) & M64;
    z = ((z ^ (z >> 27n)) * FM2) & M64;
    return z ^ (z >> 31n);
  }
  /** 32-bit draw for cell (q, r) at tick t (tick: u64, coordinates: i64 as two's complement). */
  function forceDraw(key, tick, q, r) {
    let z = mix64((key ^ (BigInt(tick) * FG)) & M64);
    z = mix64(z ^ ((BigInt.asUintN(64, BigInt(q)) * FM1) & M64));
    z = mix64(z ^ ((BigInt.asUintN(64, BigInt(r)) * FM2) & M64));
    return Number(z >> 32n);
  }
  function checkForce(k, threshold) {
    if (!Number.isInteger(k) || k < 0 || k > 5 || !Number.isInteger(threshold) || threshold < 0 || threshold > THRESHOLD_MAX) throw new Error("force direction must be 0..5 and threshold 0..2^32");
  }
  /** The force on a whole box after streaming: a fluid cell with channel k+3 occupied and channel k empty moves
   * that particle to channel k when draw < threshold. Returns the new world and the number of firings. */
  function forceWorld(world, key, tick, k, threshold) {
    checkForce(k, threshold);
    const { width: w, height: h } = world, src = (k + 3) % 6, cells = world.cells.slice();
    let fired = 0;
    for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) {
      const s = cells[r * w + q];
      if ((s & OBSTACLE) || !((s >> src) & 1) || ((s >> k) & 1)) continue;
      if (forceDraw(key, tick, q, r) >= threshold) continue;
      cells[r * w + q] = s ^ ((1 << src) | (1 << k));
      fired++;
    }
    return { world: { width: w, height: h, cells }, fired };
  }
  /** One forced tick: collide and stream as in ruleset 1, then the force at the same tick index. */
  function forcedStep(world, seed, tick, k, threshold) {
    const { post, next, impulse } = step(world, seed, tick);
    const f = forceWorld(next, forceKey(seed), tick, k, threshold);
    return { post, next: f.world, impulse, fired: f.fired };
  }
  function forcedGenesisParamsHash(seed, w, h, a, d, k, threshold, obstacles) {
    checkForce(k, threshold);
    return blake2b256("st-genesis-frc", cat(genesisParamsHash(seed, w, h, a, d, obstacles), new Uint8Array([k]), u64(threshold)));
  }
  function forcedBlockFor(world, parent, impulse, fired, k, threshold, genesisParams) {
    const [ms, p1, p2] = totals(world);
    const base = { stateRoot: stateRoot(world), mass: ms, momentum: [p1, p2], producer: ZERO32, ruleset: RULESET_FORCED, forceDir: k, forceThreshold: threshold };
    if (parent === null) return { ...base, parentHash: genesisParams, height: 0, impulse: [0, 0], forceFirings: 0, forceImpulse: [0, 0] };
    const n = parent.forceFirings + fired;
    const b = {
      ...base, parentHash: blockHash(parent), height: parent.height + 1,
      impulse: [parent.impulse[0] + impulse[0], parent.impulse[1] + impulse[1]],
      forceFirings: n, forceImpulse: [2 * n * OFFSETS[k][0], 2 * n * OFFSETS[k][1]],
    };
    // A cumulative field that leaves the supported (safe-integer) domain makes the block unbuildable here,
    // never silently rounded; the wire format itself allows 64 bits (Python and C cover that range).
    const problem = checkBlock(b);
    if (problem) throw new RangeError("cumulative header field outside the JavaScript ledger's domain: " + problem);
    return b;
  }
  function startForcedChain(seed, w, h, a, d, k, threshold, obstacles) {
    checkGenesis(seed, w, h, a, d, obstacles);
    obstacles = canonObstacles(obstacles);
    const world = genesisWorld(seed, w, h, a, d, obstacles);
    const g = forcedGenesisParamsHash(seed, w, h, a, d, k, threshold, obstacles);
    return { seed, k, threshold, worlds: [world], blocks: [forcedBlockFor(world, null, [0, 0], 0, k, threshold, g)] };
  }
  function advanceForced(chain) {
    const t = chain.blocks.length - 1;
    const { next, impulse, fired } = forcedStep(chain.worlds[t], chain.seed, t, chain.k, chain.threshold);
    const b = forcedBlockFor(next, chain.blocks[t], impulse, fired, chain.k, chain.threshold);
    chain.worlds.push(next); chain.blocks.push(b);
    return b;
  }
  /** Recompute a forced transition from the parent state and name the first rule a block breaks (section 11):
   * force parameters equal the parent's, firing count equals the recomputation, mass unchanged,
   * momentum + obstacle impulse - force impulse unchanged, state root and every header total recomputed. */
  function validateForced(parentWorld, parent, block, seed) {
    checkSeed(seed);
    const problem = checkBlock(block);
    if (problem) return { ok: false, why: problem };
    if (!eq(block.parentHash, blockHash(parent))) return { ok: false, why: "parent hash mismatch" };
    if (block.height !== parent.height + 1) return { ok: false, why: "height mismatch" };
    if (block.ruleset !== parent.ruleset || block.ruleset !== RULESET_FORCED) return { ok: false, why: "ruleset mismatch" };
    if (block.forceDir !== parent.forceDir || block.forceThreshold !== parent.forceThreshold) return { ok: false, why: "force parameters differ from the genesis commitment" };
    const { post, next, impulse, fired } = forcedStep(parentWorld, seed, parent.height, parent.forceDir, parent.forceThreshold);
    if (!collisionKeepsInvariants(parentWorld, post)) return { ok: false, why: "collision broke a cell invariant" };
    if (!eq(stateRoot(next), block.stateRoot)) return { ok: false, why: "state root does not match the recomputed transition" };
    if (block.forceFirings !== parent.forceFirings + fired) return { ok: false, why: "force firing count does not match the recomputation" };
    if (block.mass !== parent.mass) return { ok: false, why: "mass changed (a token was created or destroyed)" };
    const book = (b, i) => big(b.momentum[i], b.impulse[i]) - BigInt(b.forceImpulse[i]); // exact, no rounding
    if (book(parent, 0) !== book(block, 0) || book(parent, 1) !== book(block, 1)) return { ok: false, why: "momentum plus obstacle impulse minus force impulse changed" };
    let e;
    try { e = forcedBlockFor(next, parent, impulse, fired, parent.forceDir, parent.forceThreshold); }
    catch (err) { return { ok: false, why: "cumulative field outside the supported integer domain" }; }
    if (!eq(encodeBlock({ ...e, producer: block.producer }), encodeBlock(block))) return { ok: false, why: "header totals do not match the recomputed state" };
    return { ok: true, why: "valid", world: next };
  }

  /** Hex distance on the axial lattice, ignoring wrap-around (the explorer's box is periodic: see coneCells). */
  function hexDist(dq, dr) { return (Math.abs(dq) + Math.abs(dr) + Math.abs(dq + dr)) / 2; }
  /** Cells at tick t whose bytes can influence cell (q, r) at tick t + T: the hex ball of radius T. */
  function coneCells(q, r, T, w, h) {
    const out = new Set();
    for (let dr = -T; dr <= T; dr++) for (let dq = -T; dq <= T; dq++) {
      if (hexDist(dq, dr) <= T) out.add((((r + dr) % h) + h) % h * w + (((q + dq) % w) + w) % w);
    }
    return out;
  }

  /** Compute cell (q, r) at tick t + T from the tick-t world using ONLY its past light cone.
   * Each tick k collides the cells within T - k hex steps and streams into those within T - k - 1.
   * Returns the byte and the number of cell updates, to compare with T whole-box ticks. */
  function coneReplay(world, seed, t, q, r, T) {
    checkSeed(seed);
    const { width: w, height: h } = world;
    const wrap = (qq, rr) => (((rr % h) + h) % h) * w + (((qq % w) + w) % w);
    if (2 * T + 1 > Math.min(w, h)) throw new RangeError("cone wraps around the box");
    let cur = new Map();
    for (let dr = -T; dr <= T; dr++) for (let dq = -T; dq <= T; dq++) {
      if (hexDist(dq, dr) <= T) cur.set(dq + "," + dr, world.cells[wrap(q + dq, r + dr)]);
    }
    let updates = 0;
    for (let k = 0; k < T; k++) {
      const post = new Map();
      for (const [key, s] of cur) {
        const [dq, dr] = key.split(",").map(Number);
        const qq = (((q + dq) % w) + w) % w, rr = (((r + dr) % h) + h) % h;
        const ch = s & CHANNEL_MASK;
        post.set(key, (s & OBSTACLE) || TABLE[ch][0] === TABLE[ch][1] ? collide(s, 0) : collide(s, tieBit(seed, t + k, qq, rr)));
        updates++;
      }
      const nxt = new Map();
      for (const [key, s] of cur) {
        const [dq, dr] = key.split(",").map(Number);
        if (hexDist(dq, dr) > T - k - 1) continue;
        let out = s & OBSTACLE;
        for (let i = 0; i < 6; i++) if ((post.get((dq - OFFSETS[i][0]) + "," + (dr - OFFSETS[i][1])) >> i) & 1) out |= 1 << i;
        nxt.set(key, out);
      }
      cur = nxt;
    }
    return { byte: cur.get("0,0"), updates, boxUpdates: T * w * h };
  }

  const api = {
    blake2b256, hex, fromHex, ascii, OFFSETS, OBSTACLE, CHANNEL_MASK, MASS, P1, P2, collide, tieBit,
    genesisWorld, genesisParamsHash, stateRoot, totals, step, blockFor, blockHash, encodeBlock, validate,
    startChain, advance, hexDist, coneCells, coneReplay, TABLE,
    blake2b, forceKey, forceDraw, forceWorld, forcedStep, forcedGenesisParamsHash, forcedBlockFor, startForcedChain,
    advanceForced, validateForced, RULESET_FORCED, checkBlock,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.STLedger = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
