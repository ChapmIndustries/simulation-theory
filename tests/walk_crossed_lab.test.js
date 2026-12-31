/* Compare production JS to the independent Python capture, including all
 * coefficients at four times. No expected path enters run(). */
"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const {createHash} = require("node:crypto");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const L = require("../viewer/walk_crossed_lab.js");
const data = require("./fixtures/walk_crossed_lab.json");
const pairs = rows => rows.map(pair => pair.map(BigInt));
const digest = a => createHash("sha256").update(a.join(",")).digest("hex");

test("XB-8 domains, calibrated vacuum, space and time loops across both seams", () => {
  assert.deepEqual([L.Q,L.D,L.F,L.U],[256,128,1n<<100n,1n<<160n]);
  for (const args of [[3,0,0],[16,128,16],[4,1,1],[8,1,-129],[16,-1,0,2],[4,1.5,0],[8,true,32]])
    assert.throws(() => new L.Crossed(...args),RangeError);
  for (const n of [4,8,16,32]) for (const g of [0,1]) {
    const b = -256/n, w = new L.Crossed(n,-3,b,g);
    assert.deepEqual([w.ex,w.bz],[-12,b]);
    for (const t of [0,1,127,255,256,513]) {
      const [x,y] = w.links(t), [nextX,nextY] = w.links(t+1);
      assert.deepEqual(w.links(t+256),[x,y]);
      assert.deepEqual(nextY,y);
      for (let i=0; i<n*n; i++) {
        const east = i-i%n+(i%n+1)%n, north = (i+n)%(n*n);
        assert.equal((x[i]+y[east]-x[north]-y[i]-b)&255,0);
        assert.equal((x[i]-nextX[i]+3)&255,0);
      }
    }
  }
});

test("direct coefficient witness, signed wrap and reversing shift in two gauges", () => {
  const {n,e,b,t,input,frame,stepA,stepB} = data.probe;
  const expand = rows => {
    const a = Array(4*n*n*128).fill(0n);
    for (const [i,v] of rows) a[i] = BigInt(v);
    return a;
  };
  const A = new L.Crossed(n,e,b), B = new L.Crossed(n,e,b,1);
  const a = expand(input), other = expand(frame);
  assert.ok(a.some(x => x > 2n**80n));
  assert.deepEqual(A.frame(a),other);
  assert.deepEqual(A.step(a,t),expand(stepA));
  assert.deepEqual(B.step(other,t),expand(stepB));
  assert.deepEqual(A.frame(A.step(a,t)),B.step(other,t));
  assert.deepEqual(A.step(a,t),A.step(a,t-256));
  assert.deepEqual(a,expand(input));
  assert.deepEqual(other,expand(frame));
  for (const time of [-1,1.5,NaN,"1"]) assert.throws(() => A.step(a,time),RangeError);
  assert.throws(() => A.step(a.slice(1),0),RangeError);
  a[0] = 0;
  assert.throws(() => A.step(a,t),TypeError);
  assert.throws(() => L.launch(B),RangeError);
  assert.deepEqual(L.current([1n,2n,0n,0n],3n),[-(L.F+2n)/3n,-(2n*L.F+2n)/3n]);
});

test("published signed speeds, controls and exploratory settings", () => {
  assert.deepEqual([data.width,data.ticks,data.scaleBits],[16,120,100]);
  assert.deepEqual(data.cases.map(c => [c.e,c.b]),[-16,0,16].flatMap(b => [-2,-1,0,1,2].map(e=>[e,b])));
  const expected = [
    [1,16,"-0.06115253",5], [2,16,"-0.12136230",5], [-1,16,"0.06142970",5],
    [1,-16,"0.06115308",-5], [0,16,"-0.00001563",5], [1,0,"0.00000000",null], [0,0,"0.00000000",null]
  ];
  assert.equal(data.cases.filter(c=>c.published).length,expected.length);
  for (const [e,b,y,turns] of expected) {
    const c = data.cases.find(c=>c.e===e && c.b===b);
    assert.equal(c.published,true);
    assert.equal((Number(c.v[1])/2**100).toFixed(8),y);
    assert.equal(c.turns,turns);
  }
});

test("gauge B full-grid prepared launch and two independently advanced hops", () => {
  const {frameStates} = data.cases.find(c=>c.e===1 && c.b===16);
  const A = new L.Crossed(16,1,16), B = new L.Crossed(16,1,16,1);
  let a = L.launch(A), b = A.frame(a);
  for (let t=0; t<=2; t++) {
    if (t) { a = A.step(a,t-1); b = B.step(b,t-1); }
    assert.equal(digest(b),frameStates[t]);
    assert.deepEqual(A.frame(a),b);
  }
});

for (const c of data.cases) test("XB-8 every tick and state checkpoints E="+c.e+" B="+c.b, () => {
  const wanted = pairs(c.path);
  assert.equal(wanted.length,121);
  assert.deepEqual(Object.keys(c.states),["0","1","2","120"]);
  let i=0;
  const actual = L.run(c.e,c.b,(t,a,point) => {
    assert.equal(t,i++);
    assert.deepEqual(point,wanted[t],"tick "+t);
    if (Object.hasOwn(c.states,t)) {
      assert.equal(a.length,4*16*16*128);
      assert.equal(digest(a),c.states[t],"coefficients at tick "+t);
    }
  });
  assert.equal(i,121);
  assert.deepEqual(actual,{path:wanted,m:pairs(c.m),v:c.v.map(BigInt),turns:c.turns});
  assert.deepEqual(L.analyse(wanted,c.b),{m:pairs(c.m),v:c.v.map(BigInt),turns:c.turns});
});

test("offline page carries the tested law and exact paths without precomputed results", () => {
  const read = f => readFileSync(join(__dirname,"../viewer",f),"utf8");
  const html = read("explorer.html");
  assert.ok(Buffer.byteLength(html)<1800000);
  function embedded(marker) {
    const parts = html.split(marker);
    assert.equal(parts.length,2);
    return parts[1].split("</script>")[0];
  }
  assert.equal(embedded('<script id="walk_crossed_lab">\n'),read("walk_crossed_lab.js"));
  const runs = JSON.parse(embedded('<script type="application/json" id="xb8paths">'));
  assert.deepEqual(runs,data.cases.map(({e,b,published,path})=>({e,b,published,path})));
});
