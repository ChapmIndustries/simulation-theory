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
 move:forge(cs=>{cs[j]&=~1;cs[j2]|=1;})}));
"""
    p = subprocess.run([NODE, "-e", script, str(ROOT / "viewer" / "stledger.js")],
                       capture_output=True, text=True, timeout=120, check=True)
    out = json.loads(p.stdout)
    assert out["honest"] == "valid"
    assert out["create"].startswith("mass changed")
    assert out["turn"].startswith("momentum plus obstacle impulse changed")
    assert out["move"].startswith("state root does not match")
