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
