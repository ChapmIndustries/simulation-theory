/* FD. Each trial changes one expression in the offline engine. Only a
 * different numerical observation against Python earns a kill. */
"use strict";
const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {probe, cases} = require("../tests/fixtures/walk_crossed_lab.json");
const source = readFileSync(require.resolve("../viewer/walk_crossed_lab.js"), "utf8");

function compile(text) {
  const instance = {exports:{}};
  // Same CommonJS branch as a regular import, with an isolated export.
  new Function("module", text)(instance);
  return instance.exports;
}

const {n,e,b,t} = probe;
function dense(pairs) {
  const a = new Array(4*n*n*128).fill(0n);
  for (const [j,v] of pairs) a[j] = BigInt(v);
  return a;
}

const row = cases.find(c => c.e === 1 && c.b === -16);
const path = row.path.map(point => point.map(BigInt));
const probes = {
  frame: [dense(probe.frame), api => new api.Crossed(n,e,b).frame(dense(probe.input))],
  hopA: [dense(probe.stepA), api => new api.Crossed(n,e,b).step(dense(probe.input),t)],
  hopB: [dense(probe.stepB), api => new api.Crossed(n,e,b,1).step(dense(probe.frame),t)],
  first: [path[1], api => {
    const walk = new api.Crossed(16,row.e,row.b), a = api.launch(walk);
    const den = api.weights(a).reduce((u,v) => u+v);
    return api.current(api.weights(walk.step(a,0)), 4n*den);
  }],
  centre: [row.m.flat().map(BigInt), api => api.analyse(path,row.b).m.flat()],
  velocity: [row.v.map(BigInt), api => api.analyse(path,row.b).v],
  rotation: [[BigInt(row.turns)], api => [BigInt(api.analyse(path,row.b).turns)]]
};

const edits = [
  ["frame sign", "const j = -b*x*y", "const j = b*x*y", "frame"],
  ["drop frame y", "const j = -b*x*y", "const j = -b*x", "frame"],
  ["unsigned power", "power & 128 ?", "false ?", "hopA"],
  ["clock ahead", "walk.links(t)", "walk.links(t+1)", "hopA"],
  ["electric off", "e*(t % Q)", "0", "hopA"],
  ["electric sign", "- e*(t % Q)", "+ e*(t % Q)", "hopA"],
  ["magnetic A sign", "gauge ? 0 : b*x", "gauge ? 0 : -b*x", "hopA"],
  ["magnetic B sign", "gauge ? -b*y : 0", "gauge ? b*y : 0", "hopB"],
  ["coin bypass", "hop(this, a, t, true)", "hop(this, a, t, false)", "hopA"],
  ["coin diagonal", "sum - E - E", "sum - E", "hopA"],
  ["east neighbour", "(x+1)%n", "(x+n-1)%n", "hopA"],
  ["north neighbour", "(y+1)%n", "(y+n-1)%n", "hopA"],
  ["wrong port", "2*stride + D*(y*n", "D*(y*n", "hopA"],
  ["east link", "k+ax[i]", "k-ax[i]", "hopA"],
  ["south link", "k-ay[i]", "k+ay[i]", "hopA"],
  ["west link", "k-ax[i]", "k+ax[i]", "hopA"],
  ["launch spin", "b > 0 ? 1n : -1n", "1n", "first"],
  ["preparation", "274n", "275n", "first"],
  ["real part only", "p*p + r*r", "p*p", "first"],
  ["x sign", "west-east", "east-west", "first"],
  ["y sign", "south-north", "north-south", "first"],
  ["wrong weights", "20-Math.abs(19-j)", "20", "centre"],
  ["early window", "[0,40,80]", "[0,39,78]", "centre"],
  ["truncate", "a < 0n ?", "false ?", "centre"],
  ["half interval", "80n));", "40n));", "velocity"],
  ["unsigned count", "turns--", "turns++", "rotation"],
  ["missing drift subtraction", "floor(sum, 21n)", "0n", "rotation"]
];

function difference(api, name) {
  const [expected, observe] = probes[name], observed = observe(api);
  assert.equal(observed.length, expected.length);
  for (const x of observed) assert.equal(typeof x, "bigint");
  const i = expected.findIndex((v,j) => v !== observed[j]);
  return i < 0 ? null : name+"["+i+"] expected="+expected[i]+" observed="+observed[i];
}

const clean = compile(source);
for (const name of Object.keys(probes)) assert.equal(difference(clean, name), null, name);
console.log("PASS clean", Object.keys(probes).join(","));
const seen = new Set();
for (const [label, before, after, witness] of edits) {
  assert.equal(source.split(before).length, 2, "edit must be unique: "+label);
  const edited = source.replace(before, after);
  assert.notEqual(edited, source);
  assert(!seen.has(edited), "duplicate mutant");
  seen.add(edited);
  const result = difference(compile(edited), witness);
  assert(result, "SURVIVED "+label);
  console.log("KILL", label, result);
}
console.log("PASS XB-8 JS behavioural mutants", seen.size+"/"+edits.length);
