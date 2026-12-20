#!/usr/bin/env node
"use strict";

const fs = require("node:fs");
const L = require("./stledger.js");

function decimal(s, lo, hi, name) {
  if (!/^(0|[1-9][0-9]{0,9})$/.test(s) || Number(s) < lo || Number(s) > hi) {
    throw new Error(`${name} must be a canonical decimal in ${lo}..${hi}`);
  }
  return Number(s);
}

function parse(args) {
  if (args.shift() !== "--verify") {
    throw new Error("this tool only verifies: the first argument must be --verify");
  }
  const force = [];
  if (args[0] === "--forced") {
    if (args.length < 3) throw new Error("--forced needs K and THRESHOLD");
    args.shift();
    force.push(decimal(args.shift(), 0, 5, "K"), decimal(args.shift(), 0, 2 ** 32, "THRESHOLD"));
  }
  if (args[0]?.startsWith("--")) {
    throw new Error("unknown or repeated option, or options out of order (--verify, then --forced)");
  }
  if (args.length !== 5 && args.length !== 6) throw new Error("expected SEED_HEX W H A D [OBSTACLES]");
  const [seed, width, height, numerator, denominator, walls] = args;
  if (!/^[0-9a-fA-F]{64}$/.test(seed)) throw new Error("seed must be 64 hex digits");
  const w = decimal(width, 4, 65536, "W");
  const h = decimal(height, 4, 65536, "H");
  const d = decimal(denominator, 1, 0xffffffff, "D");
  const a = decimal(numerator, 0, d, "A");
  const obstacles = walls ? walls.split(";").map(entry => {
    const pair = entry.split(",");
    if (pair.length !== 2) throw new Error("obstacles are q,r;q,r;...");
    return [decimal(pair[0], 0, w - 1, "obstacle q"), decimal(pair[1], 0, h - 1, "obstacle r")];
  }) : [];
  return {
    start: force.length ? L.startForcedChain : L.startChain,
    advance: force.length ? L.advanceForced : L.advance,
    params: [L.fromHex(seed), w, h, a, d, ...force, obstacles],
  };
}

function matches(line, block) {
  // Bind the optional producer before hashing. The next advance uses this same block.
  const suffix = / producer=([0-9a-f]{64})$/.exec(line);
  if (suffix) {
    if (block.height === 0 && suffix[1] !== "0".repeat(64)) return false;
    block.producer = L.fromHex(suffix[1]);
    line = line.slice(0, suffix.index);
  }
  // Compare canonical text directly. Never round untrusted 64-bit fields through Number.
  const fields = [block.height, L.hex(L.blockHash(block)), L.hex(block.stateRoot),
    block.mass, ...block.momentum, ...block.impulse];
  if (block.ruleset === L.RULESET_FORCED) fields.push(block.forceFirings, ...block.forceImpulse);
  return line === fields.join(" ");
}

function main() {
  let options;
  try {
    options = parse(process.argv.slice(2));
  } catch (error) {
    console.error("unusable arguments: " + error.message);
    return 2;
  }
  // Latin-1 preserves every byte, including high bits. Only LF separates records.
  const lines = fs.readFileSync(0, "latin1").split("\n");
  if (lines.at(-1) === "") lines.pop();
  if (!lines.length) {
    console.log("reject 0");
    return 4;
  }
  const chain = options.start(...options.params);
  for (let n = 0; n < lines.length; n++) {
    const block = n ? options.advance(chain) : chain.blocks[0];
    if (n) {
      chain.worlds[n - 1] = null;
      chain.blocks[n - 1] = null;
    }
    if (!matches(lines[n], block)) {
      console.log("reject " + n);
      return 4;
    }
  }
  console.log("ok " + (lines.length - 1));
  return 0;
}

process.exitCode = main();
