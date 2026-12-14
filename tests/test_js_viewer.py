"""The browser explorer's JavaScript ledger (viewer/stledger.js) must match the Python reference
bit for bit: same BLAKE2b, genesis, state roots and block hashes, over both golden files
(10 blocks on 8 x 8 with an obstacle, and 1,000 blocks on 32 x 32 with five obstacles).
Needs Node.js; GitHub's Ubuntu runners ship it. Skipped where node is missing."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_ledger_matches_python_golden_vectors():
    p = subprocess.run([NODE, str(ROOT / "viewer" / "check_golden.js"), str(ROOT / "tests" / "golden")],
                       capture_output=True, text=True, timeout=600)
    out = json.loads(p.stdout)
    assert out["failures"] == [], out["failures"]
    assert out["checks"] >= 24
    assert p.returncode == 0


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_ledger_agrees_with_python_on_a_fresh_world():
    """Not a stored vector: both languages build the same new world now and compare 20 block hashes."""
    from simtheory import ledger as L

    seed = L.H(b"st-js-check", b"fresh")
    obst = frozenset({(2, 3), (7, 1), (8, 8)})
    c = L.Chain.start(seed, 12, 10, 3, 8, obst)
    for _ in range(20):
        c.advance()
    want = [b.hash().hex() for b in c.blocks]
    script = (
        "const L=require(process.argv[1]);const s=L.fromHex(process.argv[2]);"
        "const c=L.startChain(s,12,10,3,8,[[2,3],[7,1],[8,8]]);"
        "for(let i=0;i<20;i++)L.advance(c);"
        "console.log(JSON.stringify(c.blocks.map(b=>L.hex(L.blockHash(b)))));"
    )
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js"), seed.hex()],
                       capture_output=True, text=True, timeout=120, check=True)
    assert json.loads(p.stdout) == want


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_validator_catches_each_lesson_forgery():
    """Lesson 5 claims: creating a particle breaks mass, turning one breaks momentum, and moving one
    breaks neither but fails the state-root replay. Check the claims, not just the page."""
    script = r"""
const L=require(process.argv[1]);const s=L.blake2b256("st-js-check",L.ascii("forge"));
const c=L.startChain(s,16,16,1,4,[]);for(let i=0;i<3;i++)L.advance(c);
const t=3,pw=c.worlds[t],par=c.blocks[t];const {next,impulse}=L.step(pw,s,t);
function forge(f){const w={width:16,height:16,cells:next.cells.slice()};f(w.cells);return L.validate(pw,par,L.blockFor(w,par,impulse),s).why;}
const honest=L.validate(pw,par,L.blockFor(next,par,impulse),s).why;
const i=next.cells.findIndex(b=>(b&1)&&!(b&2));
const j=next.cells.findIndex((b,idx)=>(b&1)&&!(next.cells[(idx%16+1)%16+16*Math.floor(idx/16)]&1));
const q=j%16,r=Math.floor(j/16),j2=r*16+(q+1)%16;
console.log(JSON.stringify({honest,
 create:forge(cs=>{const f=[0,1,2,3,4,5].find(b=>!(cs[0]>>b&1));cs[0]|=1<<f;}),
 turn:forge(cs=>{cs[i]=(cs[i]&~1)|2;}),
 move:forge(cs=>{cs[j]&=~1;cs[j2]|=1;}),
 producer:L.validate(pw,par,{...L.blockFor(next,par,impulse),producer:new Uint8Array(31)},s).why,
 producer33:L.validate(pw,par,{...L.blockFor(next,par,impulse),producer:new Uint8Array(33)},s).why,
 producerOk:L.validate(pw,par,{...L.blockFor(next,par,impulse),producer:new Uint8Array(32).fill(7)},s).why,
 extraMomentum:(()=>{const b=L.blockFor(next,par,impulse);return L.validate(pw,par,{...b,momentum:[...b.momentum,123]},s).why;})(),
 dupObstacles:L.hex(L.genesisParamsHash(s,8,8,1,2,[[3,3]]))===L.hex(L.genesisParamsHash(s,8,8,1,2,[[3,3],[3,3]])),
 shortSeed:(()=>{try{L.genesisParamsHash(new Uint8Array(31),8,8,1,2,[]);return "accepted";}catch(e){return "rejected";}})()}));
"""
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js")],
                       capture_output=True, text=True, timeout=120, check=True)
    out = json.loads(p.stdout)
    assert out["honest"] == "valid"
    assert out["create"].startswith("mass changed")
    assert out["turn"].startswith("momentum plus obstacle impulse changed")
    assert out["move"].startswith("state root does not match")
    assert out["producer"] == out["producer33"] == "producer must be exactly 32 bytes"  # Python rejects it too
    assert out["producerOk"] == "valid"  # producer is opaque when correctly sized, as in Python
    assert out["extraMomentum"] == "momentum must be two integers"
    assert out["dupObstacles"] is True  # obstacles are a set, as in Python
    assert out["shortSeed"] == "rejected"


def _js(script: str, *args: str) -> object:
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js"), *args],
                       capture_output=True, text=True, timeout=120, check=True)
    return json.loads(p.stdout)


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_blake2b_matches_hashlib_across_lengths_and_personalisations():
    import hashlib

    lengths = [0, 1, 31, 32, 63, 64, 127, 128, 129, 255, 256, 257, 1024]
    persons = ["", "st-rand", "st-genesis-par", "abcdefghijklmnop"]
    script = (
        "const L=require(process.argv[1]);const lens=JSON.parse(process.argv[2]),ps=JSON.parse(process.argv[3]);"
        "const out={};for(const p of ps)for(const n of lens){const d=new Uint8Array(n);for(let i=0;i<n;i++)d[i]=(i*7+3)&255;"
        "out[p+'|'+n]=L.hex(L.blake2b256(p,d));}console.log(JSON.stringify(out));"
    )
    got = _js(script, json.dumps(lengths), json.dumps(persons))
    for p in persons:
        for n in lengths:
            data = bytes((i * 7 + 3) & 255 for i in range(n))
            assert got[f"{p}|{n}"] == hashlib.blake2b(data, digest_size=32, person=p.encode()).hexdigest(), (p, n)


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_and_python_validators_agree_on_every_header_mutation():
    """Differential acceptance: the same honest block, mutated one field at a time, must be accepted
    or rejected identically by ledger.validate (Python) and STLedger.validate (JavaScript)."""
    from dataclasses import replace

    from simtheory import ledger as L

    seed = L.H(b"st-js-check", b"differential")
    obst = frozenset({(4, 4), (9, 2)})
    c = L.Chain.start(seed, 12, 12, 1, 4, obst)
    for _ in range(3):
        c.advance()
    parent_world, parent = c.world, c.blocks[-1]
    honest = c.advance()
    z = bytes(32)
    m, p, i = honest.mass, honest.momentum, honest.obstacle_impulse
    cases = {
        "honest": honest,
        "other producer": replace(honest, producer=b"\x07" * 32),
        "producer 31": replace(honest, producer=bytes(31)),
        "producer 33": replace(honest, producer=bytes(33)),
        "producer 0": replace(honest, producer=b""),
        "parent hash": replace(honest, parent_hash=z),
        "height": replace(honest, height=honest.height + 1),
        "ruleset": replace(honest, ruleset=2),
        "mass": replace(honest, mass=m + 1),
        "momentum": replace(honest, momentum=(p[0] + 1, p[1])),
        "impulse": replace(honest, obstacle_impulse=(i[0], i[1] - 1)),
        "momentum and impulse offset": replace(honest, momentum=(p[0] + 1, p[1]), obstacle_impulse=(i[0] - 1, i[1])),
        "state root": replace(honest, state_root=z),
    }

    def py_ok(b):
        try:
            L.validate(parent_world, parent, b, seed)
            return True
        except L.InvalidBlock:
            return False

    def enc(b):
        return {"parentHash": b.parent_hash.hex(), "height": b.height, "ruleset": b.ruleset, "stateRoot": b.state_root.hex(),
                "mass": b.mass, "momentum": list(b.momentum), "impulse": list(b.obstacle_impulse), "producer": b.producer.hex()}

    payload = {"parent": enc(parent), "world": parent_world.cells.hex(), "seed": seed.hex(),
               "cases": {k: enc(b) for k, b in cases.items()}}
    script = r"""
const L=require(process.argv[1]);const P=JSON.parse(process.argv[2]);
const dec=b=>({...b,parentHash:L.fromHex(b.parentHash),stateRoot:L.fromHex(b.stateRoot),producer:L.fromHex(b.producer)});
const world={width:12,height:12,cells:L.fromHex(P.world)};const out={};
for(const [k,b] of Object.entries(P.cases))out[k]=L.validate(world,dec(P.parent),dec(b),L.fromHex(P.seed)).ok;
const h=dec(P.cases.honest);
out["extra momentum component (JS only)"]=L.validate(world,dec(P.parent),{...h,momentum:[...h.momentum,1]},L.fromHex(P.seed)).ok;
out["extra impulse component (JS only)"]=L.validate(world,dec(P.parent),{...h,impulse:[...h.impulse,1]},L.fromHex(P.seed)).ok;
console.log(JSON.stringify(out));
"""
    js = _js(script, json.dumps(payload))
    for k, b in cases.items():
        assert js[k] == py_ok(b), k
    assert js["honest"] and js["other producer"]
    assert sum(js.values()) == 2  # everything else rejected


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_cone_replay_equals_whole_box_and_python():
    """Lesson 6's button: a cell computed from its light cone alone equals the whole-box result,
    and both equal the Python reference world; cone work is (T + 1)^3 - 1 cell updates."""
    from simtheory import ledger as L

    seed = L.H(b"st-js-check", b"cone")
    obst = frozenset({(5, 5), (6, 5), (12, 9)})
    c = L.Chain.start(seed, 24, 20, 1, 4, obst)
    worlds = [c.world]
    for _ in range(10):
        c.advance()
        worlds.append(c.world)
    probes = [(q, r, T) for T in (1, 4, 8) for q in (0, 7, 13, 23) for r in (0, 9, 19)]
    script = (
        "const L=require(process.argv[1]);const s=L.fromHex(process.argv[2]);const pr=JSON.parse(process.argv[3]);"
        "const c=L.startChain(s,24,20,1,4,[[5,5],[6,5],[12,9]]);L.advance(c);L.advance(c);"
        "console.log(JSON.stringify(pr.map(([q,r,T])=>{const o=L.coneReplay(c.worlds[2],s,2,q,r,T);return [o.byte,o.updates];})));"
    )
    got = _js(script, seed.hex(), json.dumps(probes))
    for (q, r, T), (byte, updates) in zip(probes, got):
        assert byte == worlds[2 + T].get(q, r), (q, r, T)
        assert updates == (T + 1) ** 3 - 1


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_genesis_rejects_what_python_and_c_reject():
    """SPEC_CoreLedger v0.3 sections 2 and 6: an obstacle outside the box changes the commitment but not the
    state, so all three implementations must refuse it (Codex review of PR #28 found JavaScript accepting it)."""
    from simtheory import ledger as L

    cases = {
        "outside_q": [8, 8, 1, 2, [[8, 0]]], "outside_r": [8, 8, 1, 2, [[0, 8]]], "negative": [8, 8, 1, 2, [[-1, 0]]],
        "fraction": [8, 8, 1, 2, [[1.5, 0]]], "triple": [8, 8, 1, 2, [[1, 1, 1]]], "side_3": [3, 8, 1, 2, []],
        "side_big": [65537, 8, 1, 2, []], "a_gt_d": [8, 8, 3, 2, []], "d_wide": [8, 8, 1, 2 ** 32, []],
        "ok": [8, 8, 1, 2, [[7, 7], [0, 0]]],
    }
    script = (
        "const L=require(process.argv[1]);const cs=JSON.parse(process.argv[2]);const s=new Uint8Array(32);const o={};"
        "for(const [n,[w,h,a,d,ob]] of Object.entries(cs)){o[n]=['genesisParamsHash','genesisWorld','startChain'].map(f=>{"
        "try{L[f](s,w,h,a,d,ob);return 'accepted';}catch(e){return 'rejected';}});}console.log(JSON.stringify(o));"
    )
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js"), json.dumps(cases)],
                       capture_output=True, text=True, timeout=120, check=True)
    out = json.loads(p.stdout)
    for name, (w, h, a, d, ob) in cases.items():
        want = "accepted" if name == "ok" else "rejected"
        assert out[name] == [want] * 3, name
        if name not in ("fraction", "triple"):  # Python agrees on every integer case
            try:
                L.genesis_params_hash(bytes(32), w, h, a, d, frozenset(map(tuple, ob)))
                L.genesis_world(bytes(32), w, h, a, d, frozenset(map(tuple, ob)))
                py = "accepted"
            except (ValueError, OverflowError):
                py = "rejected"
            assert py == want, name


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_genesis_commitment_with_a_very_large_obstacle_list():
    """150,000 obstacles: more than a JavaScript engine accepts as spread arguments (ChatGPT review of PR #29)."""
    from simtheory import ledger as L

    obst = frozenset((q, r) for r in range(3) for q in range(50000))
    script = (
        "const L=require(process.argv[1]);const o=[];for(let r=0;r<3;r++)for(let q=0;q<50000;q++)o.push([q,r]);"
        "console.log(L.hex(L.genesisParamsHash(new Uint8Array(32),65536,4,1,2,o)));"
    )
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js")],
                       capture_output=True, text=True, timeout=120, check=True)
    assert p.stdout.strip() == L.genesis_params_hash(bytes(32), 65536, 4, 1, 2, obst).hex()


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_forced_ledger_agrees_with_python_on_fresh_worlds():
    """Ruleset 3 in JavaScript (third implementation of SPEC_CoreLedger section 11): every block hash and firing
    count of fresh chains, all six directions, thresholds from never to always, plus the PRF at the domain edges."""
    import random

    from simtheory import forced_ledger as F
    from simtheory.contracts import forcing

    rng = random.Random(29)
    cases = []
    for k in range(6):
        thr = [0, 1 << 32, rng.randrange(1 << 32), 1 << 30, (1 << 32) - 1, 1 << 31][k]
        w, h = rng.randint(4, 11), rng.randint(4, 11)
        cells = [(q, r) for q in range(w) for r in range(h)]
        cases.append({"seed": rng.randbytes(32).hex(), "w": w, "h": h, "a": rng.randint(1, 3), "d": 4, "k": k,
                      "thr": thr, "obst": [list(c) for c in rng.sample(cells, len(cells) // 6)], "ticks": 12})
    want = []
    for c in cases:
        ch = F.ForcedChain.start(bytes.fromhex(c["seed"]), c["w"], c["h"], c["a"], c["d"], c["k"], c["thr"],
                                 frozenset(map(tuple, c["obst"])))
        for _ in range(c["ticks"]):
            ch.advance()
        want.append([[b.hash().hex(), b.force_firings, b.encode().hex()] for b in ch.blocks])
    assert sum(w[-1][1] for w in want) > 50  # the force really fires in these chains
    lo, hi = -(1 << 63), (1 << 63) - 1
    pts = [[0, 0, 0], [(1 << 64) - 1, lo, hi], [1 << 63, hi, lo], [12345, -1, -1], [(1 << 64) - 2, 7, lo]]
    key = forcing.key_from_seed(bytes(range(32)))
    script = (
        "const L=require(process.argv[1]);const cs=JSON.parse(process.argv[2]);const pts=JSON.parse(process.argv[3]);"
        "const chains=cs.map(c=>{const ch=L.startForcedChain(L.fromHex(c.seed),c.w,c.h,c.a,c.d,c.k,c.thr,c.obst);"
        "for(let i=0;i<c.ticks;i++)L.advanceForced(ch);"
        "const ok=ch.blocks.slice(1).every((b,i)=>L.validateForced(ch.worlds[i],ch.blocks[i],b,ch.seed).ok);"
        "return {ok,rows:ch.blocks.map(b=>[L.hex(L.blockHash(b)),b.forceFirings,L.hex(L.encodeBlock(b))])};});"
        "const s=new Uint8Array(32).map((_,i)=>i);const key=L.forceKey(s);"
        "console.log(JSON.stringify({chains,key:key.toString(),"
        "draws:pts.map(([t,q,r])=>L.forceDraw(key,BigInt(t),BigInt(q),BigInt(r)))}));"
    )
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js"), json.dumps(cases),
                        json.dumps([[str(x) for x in pt] for pt in pts])],
                       capture_output=True, text=True, timeout=300, check=True)
    out = json.loads(p.stdout)
    assert [c["rows"] for c in out["chains"]] == want
    assert all(c["ok"] for c in out["chains"])
    assert int(out["key"]) == key
    assert out["draws"] == [forcing.draw(key, *pt) for pt in pts]


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_forced_validator_names_each_forgery():
    """The same forgeries the Python validator rejects (runs/2026-12-12_forced_channel_chain.md), in JavaScript."""
    script = r"""
const L=require(process.argv[1]);const s=L.blake2b256("st-js-check",L.ascii("forced"));
const walls=[];for(const r of [0,9])for(let q=0;q<16;q++)walls.push([q,r]);
const c=L.startForcedChain(s,16,10,1,3,0,1<<30,walls);for(let i=0;i<8;i++)L.advanceForced(c);
const pw=c.worlds[7],par=c.blocks[7],b=c.blocks[8];
const v=(x)=>L.validateForced(pw,par,x,s).why;
console.log(JSON.stringify({fired:b.forceFirings,honest:v(b),
 direction:v({...b,forceDir:1}),threshold:v({...b,forceThreshold:b.forceThreshold*2}),
 firings:v({...b,forceFirings:b.forceFirings+1}),
 hidden:v({...b,forceFirings:0,forceImpulse:[0,0]}),
 balanced:v({...b,forceFirings:b.forceFirings+1,forceImpulse:[b.forceImpulse[0]+2,b.forceImpulse[1]],momentum:[b.momentum[0]+2,b.momentum[1]]}),
 impulseOnly:v({...b,forceImpulse:[b.forceImpulse[0]+2,b.forceImpulse[1]]}),
 root:v({...b,stateRoot:new Uint8Array(32)}),mass:v({...b,mass:b.mass+1}),
 ruleset:v({...b,ruleset:1}),producer:v({...b,producer:new Uint8Array(32).fill(9)}),
 floatDir:v({...b,forceDir:0.5}),wrongParams:(()=>{const o=L.startForcedChain(s,16,10,1,3,1,1<<30,walls);
   return L.hex(o.blocks[0].parentHash)!==L.hex(c.blocks[0].parentHash);})()}));
"""
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js")],
                       capture_output=True, text=True, timeout=120, check=True)
    out = json.loads(p.stdout)
    assert out["fired"] > 0 and out["honest"] == "valid" and out["producer"] == "valid" and out["wrongParams"] is True
    assert out["direction"] == out["threshold"] == "force parameters differ from the genesis commitment"
    assert out["firings"] == out["hidden"] == out["balanced"] == "force firing count does not match the recomputation"
    assert out["impulseOnly"].startswith("momentum plus obstacle impulse minus force impulse changed")
    assert out["root"].startswith("state root does not match")
    assert out["mass"].startswith("mass changed")
    assert out["ruleset"] == "ruleset mismatch" and out["floatDir"] == "force fields out of range"


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_ledger_is_strict_and_exact_at_the_edge_of_its_integer_domain():
    """Round 2 reviews of PR #29 (ChatGPT P2-R2-01/02, Grok P2): the JavaScript ledger supports header integers with
    |x| < 2^53 only. Inside that domain the conservation book is exact (BigInt), and anything outside it, or any
    malformed header, is refused by the encoder and both validators, never rounded or silently converted."""
    script = r"""
const L=require(process.argv[1]);const s=L.blake2b256("st-js-check",L.ascii("edge"));
const walls=[];for(const r of [0,9])for(let q=0;q<16;q++)walls.push([q,r]);
const c=L.startForcedChain(s,16,10,1,3,0,1<<30,walls);for(let i=0;i<6;i++)L.advanceForced(c);
const pw=c.worlds[5],par=c.blocks[5],b=c.blocks[6];
const thr=(f)=>{try{f();return "ok";}catch(e){return e.constructor.name;}};
// The book where float sums would round: obstacle and force impulse near 2^53, momentum off by one.
const D=Number.MAX_SAFE_INTEGER-1-Math.max(Math.abs(par.impulse[0]),Math.abs(par.forceImpulse[0]),Math.abs(b.impulse[0]),Math.abs(b.forceImpulse[0]))-8;
const par2={...par,impulse:[par.impulse[0]+D,par.impulse[1]],forceImpulse:[par.forceImpulse[0]+D,par.forceImpulse[1]]};
const shift=(x,dm)=>({...x,parentHash:L.blockHash(par2),impulse:[x.impulse[0]+D,x.impulse[1]],forceImpulse:[x.forceImpulse[0]+D,x.forceImpulse[1]],momentum:[x.momentum[0]+dm,x.momentum[1]]});
const big=Number.MAX_SAFE_INTEGER;
console.log(JSON.stringify({
 floatsWouldRound:(par2.momentum[0]+par2.impulse[0])+1===(par2.momentum[0]+par2.impulse[0])+2||D>2**52,
 bookOffByOne:L.validateForced(pw,par2,shift(b,1),s).why,
 bookExactPasses:L.validateForced(pw,par2,shift(b,0),s).why,
 enc:{dir256:thr(()=>L.encodeBlock({...b,forceDir:256})),dirNeg:thr(()=>L.encodeBlock({...b,forceDir:-1})),
  negFirings:thr(()=>L.encodeBlock({...b,forceFirings:-1})),negMass:thr(()=>L.encodeBlock({...b,mass:-1})),
  shortRoot:thr(()=>L.encodeBlock({...b,stateRoot:new Uint8Array(31)})),longProducer:thr(()=>L.encodeBlock({...b,producer:new Uint8Array(33)})),
  vec3:thr(()=>L.encodeBlock({...b,forceImpulse:[1,2,3]})),unsafe:thr(()=>L.encodeBlock({...b,forceFirings:2**53})),
  thrBig:thr(()=>L.encodeBlock({...b,forceThreshold:2**32+1})),hashBad:thr(()=>L.blockHash({...b,height:1.5})),honest:thr(()=>L.encodeBlock(b)),
  plainNegHeight:thr(()=>L.encodeBlock({...b,ruleset:1,height:-1}))},
 val:{unsafeFirings:L.validateForced(pw,par,{...b,forceFirings:2**53},s).why,unsafeImpulse:L.validateForced(pw,par,{...b,impulse:[2**53,0]},s).why,
  dir256:L.validateForced(pw,par,{...b,forceDir:256},s).why},
 build:{atEdge:thr(()=>L.forcedBlockFor(c.worlds[6],{...par,forceFirings:big},[0,0],1,0,1<<30)),
  impulseEdge:thr(()=>L.forcedBlockFor(c.worlds[6],{...par,forceFirings:2**52},[0,0],1,0,1<<30)),
  obstacleEdge:thr(()=>L.forcedBlockFor(c.worlds[6],{...par,impulse:[big,0]},[1,0],0,0,1<<30)),
  fine:thr(()=>L.forcedBlockFor(c.worlds[6],par,[0,0],1,0,1<<30))},
 plainForcedBlock:L.validate(pw,par,b,s).why}));
"""
    out = _js(script)
    assert out["floatsWouldRound"] is True
    assert out["bookOffByOne"].startswith("momentum plus obstacle impulse minus force impulse changed")
    assert out["bookExactPasses"] == "header totals do not match the recomputed state"  # book itself balances
    assert out["enc"].pop("honest") == "ok"
    assert set(out["enc"].values()) == {"RangeError"}, out["enc"]
    assert out["val"] == {"unsafeFirings": "malformed header integer", "unsafeImpulse": "impulse must be two integers",
                          "dir256": "force fields out of range"}
    assert out["build"] == {"atEdge": "RangeError", "impulseEdge": "RangeError", "obstacleEdge": "RangeError", "fine": "ok"}
    assert out["plainForcedBlock"] == "ruleset mismatch"


MANIFEST = ROOT / "runs" / "2026-12-12_forced_channel_chain.json"
CHECK_FORCED = ROOT / "viewer" / "check_forced_chains.js"


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_ledger_rebuilds_the_start_of_a_published_forced_chain():
    """viewer/check_forced_chains.js --quick: the first 300 blocks of the first published channel chain (128 x 34,
    walls, force), built by the JavaScript ledger from the manifest's parameters, against the Python engines.
    The full check (four chains, 5,136 blocks each, published tip hashes) runs in CI's javascript-implementation job."""
    from simtheory import forced_ledger as F

    p = subprocess.run([NODE, str(CHECK_FORCED), str(MANIFEST), "--quick"], capture_output=True, text=True, timeout=600)
    out = json.loads(p.stdout)
    assert p.returncode == 0 and out["failures"] == [] and out["mode"] == "quick"
    r = json.loads(MANIFEST.read_text())["runs"][0]
    walls = frozenset((q, row) for row in (0, r["H"] + 1) for q in range(r["W"]))
    c = F.ForcedChain.start(bytes.fromhex(r["seed_hex"]), r["W"], r["H"] + 2, r["a"], r["d"], r["k"], r["threshold"], walls)
    for _ in range(300):
        c.advance_fast()
    b = c.blocks[-1]
    (got,) = out["chains"]
    assert got["height"] == 300 and got["tip_hash"] == b.hash().hex()
    assert got["blocks_validated"] == 300 // 16 + 1  # every 16th block and the last, honest accepted, forged rejected
    assert got["genesis_params"] == c.blocks[0].parent_hash.hex() == r["genesis_params"]
    assert (got["firings"], got["force_impulse"], got["obstacle_impulse"]) == (
        b.force_firings, list(b.force_impulse), list(b.obstacle_impulse))
    assert b.force_firings > 100  # the force really acts in these 300 blocks


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_forced_chain_check_refuses_an_edited_manifest(tmp_path):
    """The four identities are pinned in the script: a manifest with a changed tip hash, a dropped run or a shorter
    terminal height must fail before any chain is built, whatever it says about itself."""
    pub = json.loads(MANIFEST.read_text())
    edits = [json.loads(json.dumps(pub)) for _ in range(3)]
    edits[0]["runs"][2]["tip_hash"] = "00" * 32
    edits[1]["runs"].pop()
    for r in edits[2]["runs"]:
        r["terminal_height"], r["blocks"] = 3, 4
    for n, e in enumerate(edits):
        f = tmp_path / f"m{n}.json"
        f.write_text(json.dumps(e))
        p = subprocess.run([NODE, str(CHECK_FORCED), str(f)], capture_output=True, text=True, timeout=60)
        out = json.loads(p.stdout)
        assert p.returncode == 1 and out["chains"] == [], n
        assert out["failures"] == ["the manifest does not hold exactly the four published chain identities"]


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_explorer_page_script_parses_and_uses_only_exported_ledger_functions(tmp_path):
    """The page is not run in CI (no browser there), so at least: its script is valid JavaScript, every `L.name` it
    uses is exported by stledger.js, and the driven-channel world it offers is a valid ruleset 3 chain whose three
    header forgeries are rejected for the reasons lesson 7 gives."""
    import re

    html = (ROOT / "viewer" / "explorer.html").read_text()
    script = html.split("<script>")[1].split("</script>")[0]
    f = tmp_path / "page.js"
    f.write_text(script)
    subprocess.run([NODE, "--check", str(f)], check=True, capture_output=True, text=True, timeout=60)
    used = sorted(set(re.findall(r"\bL\.([A-Za-z0-9_]+)", script)))
    m = re.search(r"const CHANNEL = \{ w: (\d+), h: (\d+), k: (\d+), threshold: 1 << (\d+) \}", script)
    assert m, "the page's channel parameters moved; update this test"
    w, h, k, shift = map(int, m.groups())
    js = r"""
const L=require(process.argv[1]);const used=JSON.parse(process.argv[2]);const [w,h,k,thr]=JSON.parse(process.argv[3]);
const s=L.blake2b256("st-explorer",L.ascii("hello universe"));
const walls=[];for(const r of [0,h-1])for(let q=0;q<w;q++)walls.push([q,r]);
const c=L.startForcedChain(s,w,h,1,4,k,thr,walls);for(let i=0;i<40;i++)L.advanceForced(c);
const pw=c.worlds[39],par=c.blocks[39],b=c.blocks[40];const v=(x)=>L.validateForced(pw,par,x,s).why;
console.log(JSON.stringify({missing:used.filter(n=>!(n in L)),fired:b.forceFirings,honest:v(b),
 hide:v({...b,forceFirings:0,forceImpulse:[0,0]}),
 extra:v({...b,forceFirings:b.forceFirings+1,forceImpulse:[b.forceImpulse[0]+2,b.forceImpulse[1]],momentum:[b.momentum[0]+2,b.momentum[1]]}),
 harder:v({...b,forceThreshold:b.forceThreshold*2}),
 book:c.blocks.every(x=>x.momentum[0]+x.impulse[0]-x.forceImpulse[0]===c.blocks[0].momentum[0]&&x.mass===c.blocks[0].mass)}));
"""
    out = _js(js, json.dumps(used), json.dumps([w, h, k, 1 << shift]))
    assert out["missing"] == []
    assert out["fired"] > 0 and out["honest"] == "valid" and out["book"] is True
    assert out["hide"] == out["extra"] == "force firing count does not match the recomputation"
    assert out["harder"] == "force parameters differ from the genesis commitment"


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_explorer_long_run_reference_is_what_the_page_embeds_and_both_ledgers_rebuild_its_start():
    """Lesson 7 shows a pre-computed 20,000-block run of the page's own channel. The constant in the page must equal
    the stored record; the script's 600-block record must come out the same from the JavaScript ledger now and from
    the Python ledger (block hashes at 200 and 600, firings, impulses, per-row integer sums). The full 20,000 blocks
    were re-derived with Python once (experiments/explorer_channel_reference.py, about a minute; see the run note)."""
    import importlib.util
    import re

    ref = json.loads((ROOT / "runs" / "2026-12-13_explorer_channel_reference.json").read_text())
    html = (ROOT / "viewer" / "explorer.html").read_text()
    m = re.search(r"^const CHANNEL_REF = (\{.*\});$", html, re.M)
    assert m, "the page's embedded reference moved; update this test"
    assert json.loads(m.group(1)) == {**ref["page"], "spread": ref["spread"]}
    c = re.search(r"const CHANNEL = \{ w: (\d+), h: (\d+), k: (\d+), threshold: 1 << (\d+) \}", html)
    ch = ref["channel"]
    assert c and [int(x) for x in c.groups()] == [ch["w"], ch["h"], ch["k"], ch["threshold"].bit_length() - 1]
    assert ch["threshold"] == 1 << 24 and (ch["a"], ch["d"]) == (1, 4)
    assert ref["page"]["blocks"] == 20000 and ref["page"]["hash200"] == ref["quick"]["hash200"]
    # The density in every derived number is that of the fluid rows. The header's total mass also counts particles
    # inside the wall rows for one tick (the first version used it and was 2.8% high; found by review).
    cells = (ch["h"] - 2) * ch["w"]
    for sd in ref["seeds"]:
        fluid = sum(sd["row_mass"]) / (cells * sd["counted"])
        assert sd["density"] == pytest.approx(fluid, rel=1e-12)
        assert 0.96 < fluid / (sd["total_mass"] / cells) < 0.985
        f = 2 * sd["firings_after_warm"] / (cells * sd["counted"])
        w = (ch["h"] - 2) * 3**0.5 / 2
        assert sd["centre_predicted"] == pytest.approx(f * w * w / (8 * ref["nu_used"] * fluid), rel=1e-12)
    assert "tip.mass / cells" not in html and "total_mass / cells" not in html

    p = subprocess.run([NODE, str(ROOT / "viewer" / "make_channel_reference.js"), "--quick"],
                       capture_output=True, text=True, timeout=600, check=True)
    assert json.loads(p.stdout)["quick"] == ref["quick"]

    spec = importlib.util.spec_from_file_location("ecr", ROOT / "experiments" / "explorer_channel_reference.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    q = ref["quick"]
    got = mod.record(ch, q["seed_text"], q["blocks"], q["warm"])
    assert {k: q[k] for k in mod.FIELDS} == got
    assert q["firings"] > 300 and sum(q["row_px2"]) > 0  # the force acts and the gas moves right


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_width_laboratory_is_what_the_page_embeds_and_its_verdict_follows_from_the_stored_numbers():
    """Lesson 7's width laboratory shows a pre-computed 12-row channel and two predictions registered before it was
    run (runs/2026-12-13_width_lab_registration.md). The constant in the page must equal the stored record; the two
    predictions must follow from the 24-row reference alone; Q, the verdict and the outcome must follow from the
    stored integer row sums; and the narrow channel's 600-block record must come out the same from the JavaScript
    and the Python ledger. The full 40,000 blocks of seed 1 were re-derived with Python once (see the run note)."""
    import importlib.util

    lab = json.loads((ROOT / "runs" / "2026-12-13_width_lab.json").read_text())
    ref = json.loads((ROOT / "runs" / "2026-12-13_explorer_channel_reference.json").read_text())
    html = (ROOT / "viewer" / "explorer.html").read_text()
    spec_e = importlib.util.spec_from_file_location("embed_width_lab", ROOT / "viewer" / "embed_width_lab.py")
    assert spec_e and spec_e.loader
    emb = importlib.util.module_from_spec(spec_e)
    spec_e.loader.exec_module(emb)
    assert emb.line() in html.split("\n"), "the page's WIDTH_LAB line is not what viewer/embed_width_lab.py builds"
    ch = lab["channel"]
    assert (ch["w"], ch["h"]) == (48, 14) and "narrow: 12, ch16: 16, ch20: 20, channel: 24" in html
    assert {k: v for k, v in ch.items() if k != "h"} == {k: v for k, v in ref["channel"].items() if k != "h"}

    # The predictions use nothing from the narrow run.
    p = subprocess.run([NODE, str(ROOT / "viewer" / "make_width_lab.js"), "--predict",
                        str(ROOT / "runs" / "2026-12-13_explorer_channel_reference.json")],
                       capture_output=True, text=True, timeout=60, check=True)
    pred = json.loads(p.stdout)["narrow"]
    assert pred == lab["summary"]["predictions"]
    shift = ref["spread"]["slip_rows"]["mean"] + 0.5
    assert pred["A"]["Q"] == pytest.approx(1 / 0.6801)
    assert pred["B"]["Q"] == pytest.approx(((12 + 2 * shift) / 12) ** 2 / ref["spread"]["nu_curvature"]["mean"])
    reg = (ROOT / "runs" / "2026-12-13_width_lab_registration.md").read_text()
    assert f"**{pred['A']['Q']:.3f}**" in reg and f"**{pred['B']['Q']:.3f}**" in reg and "3.182" in reg

    # Q per seed from the integer sums (fluid-row density, peak of a free quadratic), then the registered rule.
    import numpy as np

    qs = []
    for sd in lab["narrow"]:
        n, cells = len(sd["row_mass"]), len(sd["row_mass"]) * ch["w"]
        u = [px / 2 / ms for px, ms in zip(sd["row_px2"], sd["row_mass"])]
        c2, c1, c0 = np.polyfit(range(n), u, 2)
        peak = c0 - c1 * c1 / (4 * c2)
        rho = sum(sd["row_mass"]) / (cells * sd["counted"])
        f = 2 * sd["firings_after_warm"] / (cells * sd["counted"])
        q = 8 * rho * peak / (f * (n * 3**0.5 / 2) ** 2)
        assert sd["Q"] == pytest.approx(q, rel=1e-9) and sd["u_max"] == pytest.approx(peak, rel=1e-9)
        assert sd["counted"] == lab["blocks"] - lab["warm"] and sd["mach"] < 0.15
        qs.append(q)
    mean, se = float(np.mean(qs)), float(np.std(qs, ddof=1)) / 2
    s = lab["summary"]
    assert s["narrow"]["Q"]["mean"] == pytest.approx(mean) and s["narrow"]["Q"]["se"] == pytest.approx(se)
    for name in "AB":
        z = (mean - pred[name]["Q"]) / (se**2 + pred[name]["se"] ** 2) ** 0.5
        assert s[name]["z"] == pytest.approx(z) and s[name]["agrees"] is (abs(z) <= 3.182)
    assert s["outcome"] == "O3" and mean > pred["B"]["Q"] > pred["A"]["Q"]  # the page's prose is written for this

    p = subprocess.run([NODE, str(ROOT / "viewer" / "make_width_lab.js"), "--quick"],
                       capture_output=True, text=True, timeout=600, check=True)
    assert json.loads(p.stdout)["quick"] == lab["quick"]
    assert lab["page"]["hash200"] == lab["quick"]["hash200"]
    spec = importlib.util.spec_from_file_location("ecr", ROOT / "experiments" / "explorer_channel_reference.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    q = lab["quick"]
    assert {k: q[k] for k in mod.FIELDS} == mod.record(ch, q["seed_text"], q["blocks"], q["warm"])


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_width_laboratory_second_stage_and_supplement_follow_from_the_stored_numbers():
    """Stage 2 (runs/2026-12-13_width_lab_registration_2.md): 16 and 20 fluid rows, with model C (two numbers solved
    from the measured Q at 12 and 24 rows) registered beforehand. The predictions must follow from the first-stage
    files alone, the verdicts from the stored row sums, the short records must be equal in both ledgers, and the
    unregistered supplement (other flow scores, mean free path) must be what its script prints now."""
    import importlib.util
    import re

    import numpy as np

    runs = ROOT / "runs"
    lab_f, ref_f = runs / "2026-12-13_width_lab.json", runs / "2026-12-13_explorer_channel_reference.json"
    lab = json.loads(lab_f.read_text())
    p = subprocess.run([NODE, str(ROOT / "viewer" / "make_width_lab.js"), "--predict2", str(lab_f), str(ref_f)],
                       capture_output=True, text=True, timeout=60, check=True)
    pred = json.loads(p.stdout)
    reg = (runs / "2026-12-13_width_lab_registration_2.md").read_text()
    spec = importlib.util.spec_from_file_location("ecr", ROOT / "experiments" / "explorer_channel_reference.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    means = {12: lab["summary"]["narrow"]["Q"]["mean"], 24: lab["summary"]["wide"]["Q"]["mean"]}
    for n in (16, 20):
        d = json.loads((runs / f"2026-12-13_width_lab_rows{n}.json").read_text())
        assert d["predictions"] == pred[str(n)] and d["channel"]["h"] == n + 2
        # Model C from the two first-stage means: Q(n) = q0 (1 + x / n)^2 through (12, Q12) and (24, Q24).
        r = (means[12] / means[24]) ** 0.5
        x = (r - 1) / (1 / 12 - r / 24)
        q0 = means[24] / (1 + x / 24) ** 2
        assert pred[str(n)]["C"]["Q"] == pytest.approx(q0 * (1 + x / n) ** 2)
        assert q0 * (1 + x / 12) ** 2 == pytest.approx(means[12])
        # C's standard error: the model solved once per seed (seed i at 12 rows with seed i at 24), sd of the four / 2.
        per = []
        for s12, s24 in zip(lab["narrow"], lab["wide"]):
            ri = (s12["Q"] / s24["Q"]) ** 0.5
            xi = (ri - 1) / (1 / 12 - ri / 24)
            per.append(s24["Q"] / (1 + xi / 24) ** 2 * (1 + xi / n) ** 2)
        assert pred[str(n)]["C"]["per_seed"] == pytest.approx(per)
        assert pred[str(n)]["C"]["se"] == pytest.approx(float(np.std(per, ddof=1)) / 2)
        assert f"**{pred[str(n)]['C']['Q']:.3f} ± " in reg
        qs = []
        for sd in d["seeds"]:
            rows, cells = len(sd["row_mass"]), len(sd["row_mass"]) * 48
            assert rows == n and sd["counted"] == d["blocks"] - d["warm"] and sd["mach"] < 0.15
            u = [px / 2 / ms for px, ms in zip(sd["row_px2"], sd["row_mass"])]
            c2, c1, c0 = np.polyfit(range(rows), u, 2)
            rho = sum(sd["row_mass"]) / (cells * sd["counted"])
            f = 2 * sd["firings_after_warm"] / (cells * sd["counted"])
            qs.append(8 * rho * (c0 - c1 * c1 / (4 * c2)) / (f * (rows * 3**0.5 / 2) ** 2))
            assert sd["Q"] == pytest.approx(qs[-1], rel=1e-9)
        mean, se = float(np.mean(qs)), float(np.std(qs, ddof=1)) / 2
        means[n] = mean
        assert d["Q"]["mean"] == pytest.approx(mean) and d["Q"]["se"] == pytest.approx(se)
        for name in "ABC":
            z = (mean - d["predictions"][name]["Q"]) / (se**2 + d["predictions"][name]["se"] ** 2) ** 0.5
            assert d["verdict"][name]["z"] == pytest.approx(z) and d["verdict"][name]["agrees"] is (abs(z) <= 3.182)
        # What the page's prose says: A and B fail, C agrees.
        assert [d["verdict"][k]["agrees"] for k in "ABC"] == [False, False, True]
        q = d["quick"]
        assert {k: q[k] for k in mod.FIELDS} == mod.record(d["channel"], q["seed_text"], q["blocks"], q["warm"])
        assert d["page"]["hash200"] == q["hash200"]
    assert means[12] > means[16] > means[20] > means[24]  # the stated expectation: a steady fall with width

    sup_f = runs / "2026-12-13_width_lab_supplement.json"
    p = subprocess.run([NODE, str(ROOT / "viewer" / "make_width_lab_supplement.js"), str(ref_f), str(lab_f),
                        str(runs / "2026-12-13_width_lab_rows16.json"), str(runs / "2026-12-13_width_lab_rows20.json")],
                       capture_output=True, text=True, timeout=600, check=True)
    sup = json.loads(sup_f.read_text())
    assert json.loads(p.stdout) == sup
    for m in sup["mean_free_path"]:
        assert m["mean_free_path_cells"] == pytest.approx(m["particles"] / m["colliding"]) and 9 < m["mean_free_path_cells"] < 10
        assert m["knudsen"] == pytest.approx(m["mean_free_path_cells"] / (m["rows"] * 3**0.5 / 2))
    for n in ("12", "16", "20", "24"):  # every score is above the textbook 1.47 at every width
        assert min(sup["alternatives"][n][k]["mean"] for k in ("Q", "Q_centre", "Q_flow")) > 1.65
    assert abs(sup["B_worst_case"]["z"]) > 3.182
    for n in ("16", "20"):  # linked errors can only widen B's margin, so they bring it nearer
        w = sup["B_worst_case"]["stage2"][n]
        assert 3.182 < abs(w["z"]) < abs(w["z_registered"])

    # The registered wide-channel numbers the page quotes are the ones in the Poiseuille run note.
    html = (ROOT / "viewer" / "explorer.html").read_text()
    m = re.search(r"const REG_WIDE = (\[\[.*\]\]);", html)
    assert m
    note = (runs / "2026-12-12_fhp_poiseuille.md").read_text()
    for rows, nu, s1, s2 in json.loads(m.group(1)):
        line = next(ln for ln in note.splitlines() if ln.startswith(f"H {rows:3d} "))
        assert f"nu {nu:.4f}" in line and f"no-slip plane beyond wall rows {s1:.2f} / {s2:.2f}" in line
