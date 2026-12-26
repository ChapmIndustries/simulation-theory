/* CE-2. The mutation runner calls the same short numerical witnesses
 * directly. The normal Node run adds complete four-history parity. */
"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const witnessesOnly = process.argv[2] === "--witnesses";
const L = require(witnessesOnly ? process.argv[3] : "../viewer/walk_light_lab.js");
const oracle = require("./fixtures/walk_light_lab.json");
const {cases} = oracle;
const {D} = require("../viewer/walk_waves_lab.js");
const f = 2n*D*D;
const hex = x => x.toString(16);
const words = (g,r) => [g.e[r], g.v[r], g.j[r], g.b[r], ...g.psi[r].flat()].map(hex);
const digest = row => createHash("sha256").update(JSON.stringify(row) + "\n").digest("hex");
const line = x => Array(24).fill(x);

function state(c,t) {
  let g = L.start(c.s);
  for (let i = 0; i < t; i++) g = L.step(g,c.source[i]);
  return g;
}
function witness(c,t,r) {
  return c.snapshots.find(row => row[0] === t && row[1] === r);
}

const short = {
  carrier() {
    const turns = [[1n,0n], [0n,1n], [-1n,0n], [0n,-1n]];
    for (const s of [2,3]) {
      const g = L.start(s);
      assert.deepEqual([g.t,g.B,g.s], [0n,1n << 44n,s]);
      for (const a of [g.e,g.v,g.b,g.j]) assert.deepEqual(a,line(0n));
      g.psi.forEach((spinor,r) => {
        const x = turns[r%4], y = turns[(r+3)%4];
        assert.deepEqual(spinor,[x,y,x,y]);
      });
    }
  },
  source() {
    for (const c of cases) {
      const g = state(c,1);
      assert.equal(g.B,f << 44n);
      assert.deepEqual(g.e,c.source[0].map(x => -BigInt(x)*f));
      assert.deepEqual(g.b,line(0n));
      assert.deepEqual(g.j,line(0n));
    }
  },
  phase() {
    for (const c of cases) {
      const g = state(c,2), u = L.step(g,c.source[2]);
      assert.deepEqual(u.v, g.v.map((v,r) => f*(v - 355n*g.e[r])));
      assert.equal(u.B,f*g.B);
    }
  },
  transport() {
    for (const c of cases) {
      for (const t of [1,2,4]) {
        const g = state(c,t);
        for (const r of [0,1,4,12,23]) {
          assert.deepEqual(g.psi[r].flat().map(hex),witness(c,t,r).slice(7),
            "spinor at tick " + t + ", stripe " + r);
        }
      }
    }
  },
  current() {
    for (const c of cases) {
      const g = state(c,4);
      assert.ok(g.j.some(x => x !== 0n));
      for (const r of [0,1,4,12,23]) assert.equal(hex(g.j[r]),witness(c,4,r)[5]);
    }
  },
  faraday() {
    for (const c of cases) {
      const g = state(c,4);
      assert.ok(g.b.some(x => x !== 0n));
      for (const r of [0,1,4,12,23]) assert.equal(hex(g.b[r]),witness(c,4,r)[6]);
    }
  },
  ampere() {
    for (const c of cases) {
      const g = state(c,4);
      for (const r of [0,1,4,12,23]) assert.equal(hex(g.e[r]),witness(c,4,r)[3]);
    }
  },
  sample() {
    for (const c of cases) {
      const g = state(c,4);
      assert.deepEqual(L.read(g).map(String),c.q80[4]);
      assert.deepEqual(L.sample(g),c.raw[4]);
    }
    // Exact negative ties in both conversions, and a case where rounding
    // straight to 24 bits would give a different result.
    const e = [-5n,-3n,-1n,1n,3n,5n], expected = [-2,-2,0,0,2,2];
    assert.deepEqual(L.read({e,B:1n<<93n}),expected.map(BigInt));
    assert.deepEqual(L.sample({e,B:1n<<37n}),expected);
    assert.deepEqual(L.sample({e:[(1n<<57n)+1n],B:1n<<94n}),[0]);
  },
  harmonic() {
    for (const c of cases) {
      for (const t of [0,1,17,128]) assert.deepEqual(L.response(c,t),c.response[t]);
    }
  },
  envelope() {
    for (const c of cases) assert.deepEqual(L.amplitude(c),c.amplitude);
    const h = 1n << 56n;
    const channels = [line(String(3n*h)),line(String(4n*h))];
    assert.deepEqual(L.amplitude({channels}),line(5));
    channels[0][0] = String(3n*h - 1n);
    assert.equal(L.amplitude({channels})[0],4);
  },
  direction() {
    for (const c of cases.filter(c => c.upper)) {
      const [a,b] = c.channels;
      assert.equal(L.forward(c),true);
      assert.equal(L.forward({channels:[a,b.map(y => String(-BigInt(y)))]}),false);
      assert.equal(L.forward({channels:[a,line("0")]}),false);
    }
    // Only the eight internal steps of the fit window enter the sum.
    for (const r of [9,10,17,18]) {
      const a = line("0"), b = line("0");
      a[r] = b[r+1] = "1";
      assert.equal(L.forward({channels:[a,b]}),r === 10 || r === 17);
    }
  }
};

function parity(c) {
  let g = L.start(c.s);
  const snapshots = [], digests = [];
  assert.equal(c.source.length,128);
  for (const rows of [c.q80,c.raw,c.response]) assert.equal(rows.length,129);
  for (let t = 0; t <= 128; t++) {
    const old = g;
    if (t) g = L.step(old,c.source[t-1]);
    const label = "tick " + t;
    assert.deepEqual([g.t,g.s,g.B],[BigInt(t),c.s,t ? old.B*f : 1n<<44n],label);
    assert.equal(g.b.reduce((a,b) => a+b),0n,label);
    for (let r = 0; r < 24; r++) {
      const u = (r+1)%24, l = (r+23)%24;
      assert.equal(2n*(g.v[r]-g.v[u]),1420n*g.b[r],label);
      if (t) {
        assert.equal(g.v[r],f*(old.v[r]-355n*old.e[r]),label);
        assert.equal(2n*(g.b[r]-f*old.b[r]),f*(old.e[u]-old.e[r]),label);
        assert.equal(g.e[r]+g.j[r]+(g.B>>44n)*BigInt(c.source[t-1][r]),
          f*old.e[r]+g.b[r]-g.b[l],label);
      }
    }
    assert.deepEqual(L.read(g).map(String),c.q80[t],label + " Q80");
    assert.deepEqual(L.sample(g),c.raw[t],label + " raw");
    assert.deepEqual(L.response(c,t),c.response[t],label + " drive");
    if ([0,1,2,4].includes(t)) {
      for (const r of [0,1,4,12,23]) snapshots.push([t,r,hex(g.B),...words(g,r)]);
    }
    if ([0,1,2,4,16,128].includes(t)) {
      digests.push([t,digest([hex(g.B),...g.e.flatMap((_,r) => words(g,r))])]);
    }
  }
  assert.deepEqual(snapshots,c.snapshots);
  assert.deepEqual(digests,c.digests);
  assert.deepEqual(L.amplitude(c),c.amplitude);
  assert.throws(() => L.step(g,c.source[0]),RangeError);
}

if (witnessesOnly) {
  // Return structured results only for genuine Node assertions. Other
  // exceptions and incomplete inventories must fail the mutation job.
  const results = [];
  for (const [name,fn] of Object.entries(short)) {
    try {
      fn();
      results.push([name,"PASS"]);
    } catch (e) {
      if (!(e instanceof assert.AssertionError) || e.code !== "ERR_ASSERTION") throw e;
      results.push([name,e.code]);
    }
  }
  process.stdout.write(JSON.stringify(results) + "\n");
} else {
  for (const [name,fn] of Object.entries(short)) test("CE " + name,fn);
  test("CE single-file payload uses module, sources, raw history and fit inputs", () => {
    const read = file => readFileSync(join(__dirname,"../viewer",file),"utf8");
    const html = read("explorer.html");
    const embedded = tag => {
      const parts = html.split(tag);
      assert.equal(parts.length,2);
      return parts[1].split("</script>")[0];
    };
    for (const name of ["walk_waves_lab","walk_light_lab"]) {
      assert.equal(embedded('<script id="' + name + '">\n'),read(name+".js"));
    }
    const data = JSON.parse(embedded('<script type="application/json" id="xb5light">'));
    const keys = ["s","upper","source","raw","channels","trig","wp","omega","measured","predicted","ratio"];
    assert.deepEqual(data,cases.map(c => Object.fromEntries(keys.map(k => [k,c[k]]))));
  });
  test("CE full XB-5 matrix and reported observables", () => {
    assert.deepEqual([L.W,L.T,oracle.width,oracle.ticks],[24,128,24,128]);
    assert.deepEqual(cases.map(c => [c.s,c.upper]),[[2,false],[2,true],[3,false],[3,true]]);
    assert.deepEqual(cases.map(c => c.measured),["6.421392044","0.463521877","3.460167590","0.421582719"]);
    assert.deepEqual(cases.map(c => c.ratio),["0.815480033","0.142622437","0.540544175","0.057912435"]);
    for (const c of cases) {
      if (c.upper) assert.equal(L.forward(c),c.forward);
      else assert.ok(c.amplitude[6] > c.amplitude[12] && c.amplitude[12] > 0);
    }
    const a = L.amplitude(cases[0]), b = L.amplitude(cases[2]);
    assert.ok(BigInt(a[12])*BigInt(b[6]) > BigInt(b[12])*BigInt(a[6]));
  });
  test("CE rejects incomplete or malformed inputs", () => {
    assert.throws(() => L.start(1),RangeError);
    assert.throws(() => L.replay(2,cases[0].source.slice(1)),RangeError);
    for (const x of [NaN,1.5,true,2**44+1]) assert.throws(() => L.step(L.start(2),line(x)),RangeError);
    for (const t of [-1,129,0.5]) assert.throws(() => L.response(cases[0],t),RangeError);
  });
  for (const c of cases) test("CE all 129 slices s=" + c.s + " drive=" + c.omega, () => parity(c));
  test("CE worker replay accepts just density and applied currents", () => {
    const c = cases[0];
    assert.deepEqual(L.replay(c.s,c.source),c.raw);
  });
}
