/* DD. The short checks compare numerical observations directly. The full
 * tests also check every projected sample and five Python state digests. */
"use strict";
const assert = require("node:assert/strict");
const {test} = require("node:test");
const {createHash} = require("node:crypto");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const probe = process.argv[2] === "--witnesses";
const L = require(probe ? process.argv[3] : "../viewer/walk_light_turn.js");
const {D} = require("../viewer/walk_waves_lab.js");
const data = require("./fixtures/walk_light_turn.json");
const tags = ["NE", "SE"], modes = ["full", "feedback-off", "phase-off"];
const f = 2n*D*D, B0 = 1n << 44n, unit = 1n << 38n;
const hex = x => x.toString(16);
const norm = ([a,b]) => a*a + b*b;
const words = (s,r) => [...s.e[r], ...s.v[r], ...s.j[r], s.b[r], ...s.psi[r].flat()].map(hex);
const digest = s => createHash("sha256").update(JSON.stringify(
  [hex(s.B), ...s.e.flatMap((_,r) => words(s,r))]) + "\n").digest("hex");

function early(check) {
  for (const c of data.cases) {
    let s = L.start(c.tag,c.mode);
    for (let t = 1; t <= 2; t++) {
      const old = s;
      s = L.step(old);
      check(s,old,c,t);
    }
  }
}

// Neighbors in the original mesh map to r+2, r+σ, r−2, r−σ.
// Check both components, including the boundaries at r = 0 and 15.
function sites(tag, check) {
  const dy = tag === "NE" ? 1 : -1;
  for (let i = 0; i < 16; i++) check(i, (i+2)%16, (i+16+dy)%16, (i+14)%16, (i+16-dy)%16);
}

const short = {
  injection() {
    const p = Array.from({length:16}, (_,r) => BigInt(Math.round(2**32*Math.cos(Math.PI*r/8))));
    for (const c of data.cases) {
      const s = L.start(c.tag,c.mode);
      assert.deepEqual([s.tag,s.mode,s.t,s.B], [c.tag,c.mode,0n,B0]);
      sites(c.tag, (i,r,u,l,d) => {
        assert.deepEqual(s.e[i], [p[i]-p[d],p[l]-p[i]]);
        assert.deepEqual(s.psi[i], [[1n,0n],[0n,-1n],[1n,0n],[0n,-1n]]);
        assert.deepEqual([s.b[i], ...s.v[i], ...s.j[i]], [0n,0n,0n,0n,0n]);
      });
    }
  },
  kick() {
    early((s,old,c) => {
      const gain = c.mode === "phase-off" ? 0n : 355n;
      assert.equal(s.B, f*old.B);
      assert.deepEqual(s.v, old.v.map((v,i) => v.map((x,j) => f*(x-gain*old.e[i][j]))));
    });
  },
  arrivals() {
    early((s,old,c,t) => {
      const row = c.snapshots.find(([tick,r]) => tick === t && r === 1);
      // The four complex amplitudes retain carrier signs lost on squaring.
      assert.deepEqual(s.psi[1].flat().map(hex),row.slice(9),[c.tag,c.mode,t].join(" "));
    });
  },
  current() {
    early((s,old,c,t) => {
      sites(c.tag, (i,r,u) => {
        assert.deepEqual(s.j[i], [
          unit*(norm(s.psi[r][0])-norm(s.psi[i][2])),
          unit*(norm(s.psi[u][1])-norm(s.psi[i][3]))
        ]);
      });
      assert.equal(s.j.flat().some(x => x !== 0n), t === 2 && c.mode !== "phase-off");
    });
  },
  faraday() {
    early((s,old,c) => {
      sites(c.tag, (i,r,u) => {
        const e = old.e, curl = e[r][1]-e[i][1]-e[u][0]+e[i][0];
        assert.equal(4n*(s.b[i]-f*old.b[i]), -f*curl);
      });
    });
  },
  ampere() {
    early((s,old,c) => {
      sites(c.tag, (i,r,u,l,d) => {
        const [jx,jy] = c.mode === "feedback-off" ? [0n,0n] : s.j[i];
        assert.deepEqual(s.e[i], [f*old.e[i][0]+s.b[i]-s.b[d]-jx, f*old.e[i][1]+s.b[l]-s.b[i]-jy]);
      });
    });
  },
  projection() {
    for (const c of data.cases) {
      let s = L.start(c.tag,c.mode);
      // Half-unit ties of both signs. Rescale the input to the readout only.
      for (const [k,n] of [[-5,-2],[-3,-2],[-1,0],[1,0],[3,2],[5,2]]) {
        const e = s.e.map(v => v.map(x => BigInt(k)*x));
        assert.equal(L.sample({...s,e,B:B0 << 25n}),n);
      }
      for (let t = 0; t <= 4; t++) {
        if (t) s = L.step(s);
        assert.equal(L.sample(s), c.trace[t]);
      }
    }
  },
  selection() {
    for (const c of data.cases) assert.deepEqual(L.select(data,c.tag,c.mode),c);
  },
  verdict() {
    assert.deepEqual(modes.map(mode => L.winner(data,mode)),["SE","tie","tie"]);
    const flipped = data.cases.map(c => ({...c,tag:c.tag === "NE" ? "SE" : "NE"}));
    assert.equal(L.winner({...data,cases:flipped},"full"),"NE");
  },
  difference() {
    // XB-6 subtracts first. Subtracting the printed rows would end in 672.
    assert.deepEqual(modes.map(mode => L.split(data,mode)),["0.009424671","0.000000000","0.000000000"]);
  },
  clock() {
    for (const {rate} of data.cases) {
      for (let t = 0; t <= 64; t++) {
        const {angle,cycles} = L.clock(rate,t);
        const radians = Number(rate)*t;
        assert.ok(Math.abs(angle - radians*180/Math.PI) < 1e-10);
        assert.ok(Math.abs(cycles - radians/(2*Math.PI)) < 1e-12);
      }
    }
  }
};

function parity(tag) {
  const cases = data.cases.filter(c => c.tag === tag);
  const states = modes.map(mode => L.start(tag,mode));
  const currents = modes.map(() => false);
  let different = false;
  for (let t = 0; t <= 64; t++) {
    for (const [m,c] of cases.entries()) {
      const old = states[m], s = t ? L.step(old) : old;
      states[m] = s;
      const where = [tag,c.mode,t].join(" ");
      assert.deepEqual([s.tag,s.mode,s.t,s.B],[tag,c.mode,BigInt(t),t ? f*old.B : B0],where);
      assert.equal(L.sample(s),c.trace[t],where);
      assert.equal(s.b.reduce((x,y) => x+y),0n,where);
      currents[m] ||= s.j.flat().some(x => x !== 0n);
      let total = 0n;
      sites(tag,(i,r,u,l,d) => {
        const rho = unit*s.psi[i].map(norm).reduce((x,y) => x+y);
        total += rho;
        const div = s.e[i][0]-s.e[l][0]+s.e[i][1]-s.e[d][1];
        assert.equal(div, c.mode === "feedback-off" ? 0n : rho-(s.B >> 4n),where);
        if (c.mode === "phase-off") assert.deepEqual(s.v[i],[0n,0n],where);
        else assert.equal(s.v[r][1]-s.v[i][1]-s.v[u][0]+s.v[i][0],1420n*s.b[i],where);
      });
      assert.equal(total,s.B,where);
      if ([0,1,2,4].includes(t)) {
        assert.deepEqual([t,1,...words(s,1)],c.snapshots.find(row => row[0] === t),where);
      }
      if ([0,1,2,4,64].includes(t)) {
        assert.deepEqual([t,digest(s)],c.digests.find(row => row[0] === t),where);
      }
    }
    const [full,off,phase] = states;
    assert.deepEqual(off.e,phase.e);
    assert.deepEqual(off.b,phase.b);
    different ||= full.e.some(([x,y],i) => off.e[i][0] !== x || off.e[i][1] !== y);
  }
  assert.ok(different);
  assert.deepEqual(currents,[true,true,false]);
  for (const s of states) assert.throws(() => L.step(s),RangeError);
}

if (probe) {
  // A mutation gets credit only for the nominated numerical assertion.
  // Other exceptions and incomplete responses fail the process.
  const names = process.argv[4] ? [process.argv[4]] : Object.keys(short);
  const rows = names.map(name => {
    try {
      short[name]();
      return [name,"PASS"];
    } catch (e) {
      if (!(e instanceof assert.AssertionError) || e.code !== "ERR_ASSERTION") throw e;
      return [name,e.code];
    }
  });
  process.stdout.write(JSON.stringify(rows) + "\n");
} else {
  test("DD six histories and the separately rounded XB-6 split", () => {
    assert.deepEqual([data.ticks,data.measured,data.predicted],[64,"0.009424671","0.009516729"]);
    assert.deepEqual(data.cases.map(c => [c.tag,c.mode,c.rate]), tags.flatMap((tag,j) =>
      modes.map((mode,i) => [tag,mode,i ? "0.432915316" : ["0.461620023","0.471044695"][j]])));
    for (const c of data.cases) {
      assert.equal(c.trace.length,65);
      assert.equal(c.trace[0],2**24);
      assert.ok(c.trace.every(Number.isSafeInteger));
      assert.deepEqual(c.snapshots.map(row => row[0]),[0,1,2,4]);
      assert.deepEqual(c.digests.map(row => row[0]),[0,1,2,4,64]);
    }
  });
  test("DD rejects unmeasured settings and invalid clocks", () => {
    for (const [tag,mode] of [["E","full"],["NE","vacuum"],["SE",null]]) {
      assert.throws(() => L.start(tag,mode), RangeError);
      assert.throws(() => L.select(data,tag,mode), RangeError);
    }
    for (const t of [-1,65,3.5,NaN,"0"]) assert.throws(() => L.clock(data.cases[0].rate,t),RangeError);
    for (const rate of [0.432915316,"0.43291531","0.4329153160","NaN"]) {
      assert.throws(() => L.clock(rate,0),RangeError);
    }
    assert.throws(() => L.split(data,"other"),RangeError);
  });
  for (const [name,check] of Object.entries(short)) test("DD " + name,check);
  test("DD offline module, measurements and size", () => {
    const read = file => readFileSync(join(__dirname,"../viewer",file),"utf8");
    const html = read("explorer.html");
    assert.ok(Buffer.byteLength(html) < 2200000);
    function embedded(marker) {
      const chunks = html.split(marker);
      assert.equal(chunks.length,2);
      return chunks[1].split("</script>")[0];
    }
    for (const name of ["walk_waves_lab","walk_light_turn"]) {
      assert.equal(embedded('<script id="' + name + '">\n'),read(name+".js"));
    }
    const payload = JSON.parse(embedded('<script type="application/json" id="xb6turn">'));
    const cases = data.cases.map(({digests,snapshots,...rest}) => rest);
    assert.deepEqual(payload,{...data,cases});
  });
  for (const tag of tags) test("DD " + tag + " all 195 samples, local constraints and both controls", () => parity(tag));
}
