**Brief EC completed against commit `42dc2aaf09a420703f151b3ffed6d790cb313003`.**

| Acceptance item | Result |
|---|---|
| Characterization before refactoring | 47 passed |
| Combined post-refactor suite | 173 passed |
| Private-copy mutation tests | 5/5 killed, 5/5 controls passed |
| Archived records rebuilt | 67/67 identical |
| Archived JSONL files reproduced | 13/13 identical with original line endings |
| Public function signatures | 46/46 matched |
| Malformed-record differential checks | 1,552/1,552 matched |
| Ruff | Clean |
| Mypy | Clean, 42 source files |
| Production line count | 1,095 → 890 |
| Golden files and `runs/` | Untouched |

All six files follow in full. SHA-256 values use UTF-8, LF and one trailing newline.

## 1. Characterization test

FILE: tests/test_record_characterization.py
```python
"""Byte and verdict snapshots taken before extraction at 42dc2aa."""

from copy import deepcopy

import pytest

from simtheory.quantum import momentum_record as M
from simtheory.quantum import record as W
from simtheory.quantum import schwinger_record as S

# Small test registrations keep full recomputation cheap. Never edit a registration in place.
IDEAL = {
    W: {0: 64, 2: 320, 4: 64, 6: 64},
    S: {3: 85, 5: 84, 6: 113, 9: 113, 10: 84, 12: 33},
    M: {0: 128, 3: 128, 4: 64, 5: 64, 6: 64, 7: 64},
}


def sample(mod, patch, case="valid"):
    t = 3 if mod is W else 2
    width = 4 if mod is S else 3
    pre = dict({W: W.PREREG, M: M.PREREG_V2, S: S.PREREG_DRAFT}[mod],
               ticks=[t], shots=512, bootstrap=4)
    extra = {}
    wire = list(range(width))
    circ = {"physical_qubits": wire}
    for kind in ("logical", "transpiled"):
        circ[kind + "_qasm3"] = kind
        circ[kind + "_qasm3_blake2b"] = W.blake(kind.encode())
    if mod is W:
        pre["min_others"] = 0
        patch.setattr(W, "PREREG", pre)
    if mod is M:
        pre["verdict_ticks"] = [t]
        pc = dict(circ, momentum=1, initial_physical_qubits=wire)
        extra["phase_check"] = M.build_phase_check(t, pre, [{"100": 8192}], [pc])
    raw = {format(i, f"0{width}b"): n for i, n in IDEAL[mod].items()}
    zero = "0" * width
    if case == "fail":
        raw = {zero: 512}
    if case == "one":
        raw = {zero: True, "1" * width: 511}
    ro = {"physical_qubits": wire, "all0": {zero: 512}, "all1": {"1" * width: 512}}
    bk = {"kind": "fake", "calibration_blake2b": W.blake(b"cal")}
    r = mod.build(t, raw, bk, circ, ro, None, deepcopy(pre), {"v": "é"}, **extra)
    assert r["record_hash"] == W.record_hash(r)
    return r, pre


def check(mod, patch, case):
    r, pre = sample(mod, patch, case)
    zero = "0" * len(r["circuit"]["physical_qubits"])
    if case == "tamper":
        r["software"]["v"] = "x"
    elif case == "header":
        r.update(schema="?", parent="x", prereg_hash="?", contract="?")
        r["prereg"]["id"] = "?"
    elif case == "zero":
        r["raw_counts"][zero] = 0
    elif case == "short":
        r["raw_counts"] = {zero[1:]: 512}
    elif case == "shots":
        r["raw_counts"] = {zero: 511}
    elif case == "texts":
        r["circuit"].update(logical_qasm3=None, transpiled_qasm3="x")
    elif case == "readout":
        r["readout"]["all1"] = {zero: 513}
    elif case == "result":
        r["result"]["pass"] = not r["result"]["pass"]
    elif case == "tick":
        r.update(ticks=7, raw_counts={"x": 512})
    elif case == "hardware":
        r["backend"].update(kind="hardware", name="ibm_kingston", job=M.V1_HARDWARE["job"])
    if case != "tamper":
        r["record_hash"] = W.record_hash(r)
    kw = {} if mod is W else {"prereg": pre}
    errors = mod.verify([r], calibration=b"x" if case == "cal" else b"cal", **kw)
    verdict = "INVALID" if errors else "PASS" if mod.run_verdict([r]) else "FAIL"
    return len(W.canonical(r)), W.record_hash(r), verdict, errors


# case, canonical byte length including stored hash, recomputed record digest, verdict
PINS = {
    W: """
valid 1877 f324300695eed6ab9505516f3cefe84adc5017d254103a28546b01c19a8606ca PASS
fail 1850 e7bb2c28259b1f18feb1f34e74b479733f79310c917423ccbd0ec69f3b757313 FAIL
one 1877 6d0bea6e67f6771436a26f8bfc47ca688df925b14924765e2b307b7aa33cb2c2 FAIL
tamper 1872 2a47a4bfc307fd91de8ee6e38edaffcf137b2dc248217378cf51c912b834d111 INVALID
header 1744 44b0efa0cac1c93c99983dde5a1a4ddb98b596f7f3f39ef0671ecd888a251f52 INVALID
zero 1876 a551b0e7378d04740e1bcd2832ffb50f810121ca2374da73f520d5101f29f124 INVALID
short 1849 af7a56e847fe8ecd8a373d5d2b2f94e0a93d0d96d9fce3700ef8a11ff345c8e3 INVALID
shots 1850 83b02a5ca49033935de0431d6ad0b43ffd35ab82154f290eff57fa0fd46f4243 INVALID
texts 1863 4b50635e985de1ded05e2ab3ad799a2505dd8a0c65626139ed68e5c5112c622e INVALID
readout 1877 aa59c7d1fdae622a3bc4ad06e97cc65c133b2d84eca7553bca38b118a35c4844 INVALID
result 1878 d2cda6c3c3517848c74674a6f5f48d4d9e4831d895a93b13008c56b6be987d53 INVALID
tick 1848 ae7142076088ecddaad518c263b9be6f8d2c3c563552d715e9c9853c76e01599 INVALID
hardware 1932 a9888a82024a21eb1083e03b4adca752e525c93d29bf1fc7dcf9a2dfe28422fb PASS
cal 1877 f324300695eed6ab9505516f3cefe84adc5017d254103a28546b01c19a8606ca INVALID
""",
    S: """
valid 2935 dc0284684b5ad034200cb3d19e6b394e0f1ffbf1f8cf95ac9718baeabbb72eef PASS
fail 2506 a353f1f11899186c6edb73d2c507d5b38c11ff66c11aa5a84f426e66f6c9ac73 FAIL
one 2518 30e1112abee888f2cf4f8caf07c7f877ea7fcd352d2a125b87ebef142c7ead06 FAIL
tamper 2930 6d1762b684f3b479ea8a96b24f5c2bf2d46b983fc3a11a066bf11bf3ed2c975f INVALID
header 2790 dbd2f60f99d600b85133c840a46865a35a5d19a31e1579cabeeec41b5f29e361 INVALID
zero 2944 915aaef20ad9fa7766250959d43be3097b7652e017aabe8d80ce1e88540ee278 INVALID
short 2883 aa003304853b615c2ef414a47191475c0b4e7c832821eb49a87e22ee60c0a484 INVALID
shots 2884 b304bf01ba9902f8255e94c93ddff8c23b7ebbf9e2c1f048f3291ff2a07e830d INVALID
texts 2921 a100d4614fce78e0cddb63e27b9247a93eb1de91d44b6b92070590f79969cbc9 INVALID
readout 2935 9d06b16ca95150a24c93875396e2a6b54d2c259f6e9a676c91160f46d58eccfc INVALID
result 2936 3d1866e7cff9a18833ea6517751d7f2960d20d5db730f39ff94997f242553810 INVALID
tick 2881 9fc915427a03eafea12e1437330b33a42576102ffdd335e80b19ad36655647f9 INVALID
hardware 2990 9e749e30652d253bfe6198537d9916b3335d26501eaa9f55a420712538b7420e INVALID
cal 2935 dc0284684b5ad034200cb3d19e6b394e0f1ffbf1f8cf95ac9718baeabbb72eef INVALID
""",
    M: """
valid 4375 1ee9a483746ff5a446c88f5a4324cdbdd8917b7ff11eb574691f18699af09c25 PASS
fail 4323 e9370296701949debb80ab70e4701512a21a15c70a05b35bd7d0bbcba0c01a44 FAIL
one 4347 54bdc524dc567965dff5e0924d5d5479801b2cb7254ba8b4e41224963c0e1796 FAIL
tamper 4370 305c59ce4a4eaf43c9b3dd24e7be2b554efd1d57c7c60e9e29859d011059b77e INVALID
header 4238 d523c24f6a2cb8ec574480ccabff659e39e651b76cbd43f2e02db73dde7fcae0 INVALID
zero 4373 2796de7627cd460d26c8aa15fb141ca50cc51c60a03dc8eeb19cc8ed37a06512 INVALID
short 4328 a8a1791213ab11a217f2a6a0612b275d869ad4c14beba495f8c93a3b8f966eca INVALID
shots 4329 c5ce3fba1a5ed6850528bc92501c941c79ceb57439b34a001b44f281813c63c3 INVALID
texts 4361 74ba2787de90f2eb5b2f0c7de75618cbb1dc05118a6fc9b8c327a9294d89d3a6 INVALID
readout 4375 145710c9c117c22f18c144a9be5a1fde714f92665b003479260f7dc41c79c953 INVALID
result 4376 14f85c84f8b3ae4336f8f789fa4984bef0a31709dc8da602fca8c2fc7008bcb5 INVALID
tick 4327 cdb120868b017e5a9d4a0d86135205add5c0770e2913fc507bed060965b1d59f INVALID
hardware 4430 52a07602ad5894317b64695fe87ff6a6f29164932d86b61805522536751e8bce INVALID
cal 4375 1ee9a483746ff5a446c88f5a4324cdbdd8917b7ff11eb574691f18699af09c25 INVALID
""",
}
ROWS = [(m, *line.split()) for m, block in PINS.items() for line in block.strip().splitlines()]


@pytest.mark.parametrize("mod,case,size,digest,verdict", ROWS, ids=[m.__name__.split(".")[-1] + "-" + c
                                                                  for m, c, *_ in ROWS])
def test_record(mod, case, size, digest, verdict, monkeypatch):
    n, h, status, errors = check(mod, monkeypatch, case)
    assert (n, h, status) == (int(size), digest, verdict)
    width = 4 if mod is S or (case == "tick" and mod is W) else 3
    bits = f"raw counts are not {width}-bit strings with positive integer counts"
    tick = "tick is not registered"
    draft = "hardware data recorded under a draft pre-registration"
    reasons = {
        "tamper": ["record hash mismatch"],
        "header": ["unknown schema", "parent link broken", "prereg hash mismatch"] + (
            ["not the frozen pre-registration", "contract, start or encoding differs from the pre-registration"]
            if mod is W else ["not the expected pre-registration or contract"]),
        "zero": [bits], "short": [bits], "shots": ["shot count wrong"],
        "texts": [k + " circuit text missing or does not match its hash" for k in ("logical", "transpiled")],
        "readout": ["readout calibration is not for this circuit's physical qubits"],
        "result": ["result does not follow from the counts"],
        "tick": {W: [bits], S: [bits, tick], M: [tick]}[mod],
        "hardware": {W: [], S: [draft], M: ["device ibm_kingston is excluded by this registration",
                                           "this job belongs to another registration"]}[mod],
    }
    t = 7 if case == "tick" else 3 if mod is W else 2
    want = [f"record 0 (t={t}): {s}" for s in reasons.get(case, [])]
    if case == "tick":
        want.append("run covers ticks [7], pre-registered [3]" if mod is W else
                    "run holds ticks [7], pre-registered [2] in that order")
    if case == "cal":
        want.append("calibration file does not match the hash in the records")
    assert errors == want


@pytest.mark.parametrize("mod", IDEAL)
def test_order_and_identity(mod, monkeypatch):
    r, pre = sample(mod, monkeypatch)
    second = deepcopy(r)
    t = r["ticks"]
    pre["ticks"] = [t, t + 1]
    r["ticks"] = t + 1
    if mod is W:
        r["raw_counts"] = {"0000": 512}
    second.update(software={})
    for item in (r, second):
        item.update(prereg=pre, prereg_hash=W.blake(W.canonical(pre)))
        if item is second:
            item["parent"] = r["record_hash"]
        item["record_hash"] = W.record_hash(item)
    kw = {} if mod is W else {"prereg": pre}
    errors = mod.verify([r, second], recompute=False, **kw)
    assert errors[0] == f"record 1 (t={t}): backend, job or software differs within the run"
    assert [e for e in errors if e.startswith("run ")] == (
        [] if mod is W else ["run holds ticks [3, 2], pre-registered [2, 3] in that order"])
    r["result"]["pass"] = second["result"]["pass"] = 1
    assert mod.run_verdict([r, second]) is (mod is W)


def test_phase_and_hardware(monkeypatch):
    r, pre = sample(M, monkeypatch)
    pc = r["phase_check"]
    k = "phase check k=1: "
    for change, expected in [
        (None, "the registered phase check is missing"),
        ({}, "phase check does not hold one circuit per registered momentum"),
        (dict(pc, raw_counts=[{}]), k + "counts are not 3-bit strings summing to the registered shots"),
        (dict(pc, circuits=[{}]), k + "circuit entry missing or for another momentum"),
        (dict(pc, circuits=[dict(pc["circuits"][0], logical_qasm3="x")]),
         k + "logical circuit text missing or does not match its hash"),
        (dict(pc, circuits=[dict(pc["circuits"][0], initial_physical_qubits=[])]),
         k + "not laid out on this walk circuit's physical qubits"),
        (dict(pc, result=[]), "phase check result does not follow from its counts"),
    ]:
        r["phase_check"] = change
        r["record_hash"] = W.record_hash(r)
        assert M.verify([r], pre, recompute=False) == ["record 0 (t=2): " + expected]
    del pre["phase_check"]
    pre["status"] = "DRAFT"
    r.update(phase_check=pc, backend={"kind": "hardware"}, prereg=pre, prereg_hash=W.blake(W.canonical(pre)))
    r["record_hash"] = W.record_hash(r)
    assert M.verify([r], pre) == [
        "record 0 (t=2): hardware data recorded under a draft pre-registration",
        "record 0 (t=2): hardware record without device name, job id or calibration hash",
        "record 0 (t=2): phase check recorded under a registration that has none",
    ]


def test_replication(monkeypatch):
    r, _ = sample(W, monkeypatch)
    r["backend"].update(name="ibm_fez", job=W.REPLICATION["first_run"]["job"])
    r["prereg_hash"] = ""
    r["record_hash"] = W.record_hash(r)
    assert W.verify_replication([r]) == ["record 0 (t=3): " + s for s in (
        "prereg hash mismatch", "a replication must be a hardware run",
        "device ibm_fez is excluded by the replication rule", "this is the first run's job, not a replication",
        "records do not carry the registered replication", "not the pre-registration this replication is of")]
    r["backend"]["job"] = ""
    assert "record 0 (t=3): device name or job id missing" in W.verify_replication([r])
```

SHA-256: `64e1d67dd62f3df8243be06d8a5877643bf8cff3c7b5d687224d7eb0a459935e`

## 2. Shared verdict engine

FILE: src/simtheory/quantum/record_engine.py
```python
"""Shared quantum-record format, deterministic draws and ordered verification."""

from __future__ import annotations

import bisect
import hashlib
import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Any, Literal, TypeVar

Data = dict[str, Any]
Key = TypeVar("Key", int, tuple[int, int])
_MASK = (1 << 64) - 1


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def blake(data: bytes) -> str:
    return hashlib.blake2b(data, digest_size=32).hexdigest()


def record_hash(record: dict[str, Any]) -> str:
    return blake(canonical({k: v for k, v in record.items() if k != "record_hash"}))


def splitmix64(seed: int, i: int) -> int:
    z = (seed + (i + 1) * 0x9E3779B97F4A7C15) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


def resamples(counts: dict[Key, int], n_boot: int, seed: int) -> Iterator[dict[Key, int]]:
    """Multinomial draws in sorted outcome order, one counter per raw shot."""
    keys = sorted(counts)
    cum, run = [], 0
    for key in keys:
        run += counts[key]
        cum.append(run)
    n = run
    for b in range(n_boot):
        tally = [0] * len(keys)
        base = b * n
        for k in range(n):
            tally[bisect.bisect_right(cum, (splitmix64(seed, base + k) * n) >> 64)] += 1
        yield {keys[i]: tally[i] for i in range(len(keys)) if tally[i]}


def _bits_ok(raw: Any, width: int) -> bool:
    return isinstance(raw, dict) and all(
        isinstance(k, str) and len(k) == width and set(k) <= {"0", "1"} and isinstance(v, int) and v > 0
        for k, v in raw.items())


def circuit_errors(circ: Data) -> Iterator[str]:
    for kind in ("logical", "transpiled"):
        text = circ.get(f"{kind}_qasm3")
        if not isinstance(text, str) or blake(text.encode()) != circ.get(f"{kind}_qasm3_blake2b"):
            yield f"{kind} circuit text missing or does not match its hash"


def measurement_errors(r: Data, width: int, prereg: Data) -> Iterator[str]:
    raw = r.get("raw_counts")
    if not _bits_ok(raw, width):
        yield f"raw counts are not {width}-bit strings with positive integer counts"
    elif r.get("shots") != sum(r["raw_counts"].values()) or r.get("shots") != prereg["shots"]:
        yield "shot count wrong"
    circ = r.get("circuit", {})
    yield from circuit_errors(circ)
    ro = r.get("readout", {})
    nq = len(circ.get("physical_qubits", []))
    if ro.get("physical_qubits") != circ.get("physical_qubits") or not (
            _bits_ok(ro.get("all0"), nq) and _bits_ok(ro.get("all1"), nq)
            and sum(ro["all0"].values()) == sum(ro["all1"].values()) == r.get("shots")):
        yield "readout calibration is not for this circuit's physical qubits"


@dataclass(frozen=True)
class Engine:
    schema: str
    contract: str
    rule: Literal["walk", "all", "subset"]
    score: Callable[[dict[str, int], int, Data], Data]
    width: Callable[[Any, Data], int]
    extra: Callable[[Data, int, Data], list[str]] | None = None

    def build(self, ticks: int, raw_counts: dict[str, int], backend: Data, circuit: Data,
              readout: Data, parent: str | None, prereg: Data, software: dict[str, str] | None,
              phase_check: Data | None = None) -> Data:
        rec: Data = {
            "schema": self.schema, "contract": self.contract, "prereg": prereg,
            "prereg_hash": blake(canonical(prereg)), "ticks": ticks,
        }
        if self.rule == "walk":
            rec.update(start=prereg["start"], encoding=prereg["encoding"])
        rec.update(shots=sum(raw_counts.values()), backend=backend, circuit=circuit,
                   raw_counts=dict(sorted(raw_counts.items())), readout=readout, software=software or {},
                   result=self.score(raw_counts, ticks, prereg), parent=parent)
        if phase_check is not None:
            rec["phase_check"] = phase_check
        rec["record_hash"] = record_hash(rec)
        return rec

    def run_verdict(self, records: list[Data]) -> bool:
        if not records:
            return False
        passed = {r["ticks"]: r["result"]["pass"] for r in records}
        pre = records[0]["prereg"]
        ticks = pre["verdict_ticks" if self.rule == "subset" else "ticks"]
        if self.rule == "walk":
            need = pre.get("min_others", 2)
            return bool(passed.get(ticks[0])) and sum(bool(passed.get(t)) for t in ticks[1:]) >= need
        return all(passed.get(t) is True for t in ticks)

    def _errors(self, r: Data, first: Data, parent: str | None, pre: Data) -> Iterator[str]:
        if r.get("schema") != self.schema:
            yield "unknown schema"
        if r.get("record_hash") != record_hash(r):
            yield "record hash mismatch"
        if r.get("parent") != parent:
            yield "parent link broken"
        if r.get("prereg_hash") != blake(canonical(r.get("prereg"))):
            yield "prereg hash mismatch"
        if self.rule == "walk":
            if r.get("prereg") != pre:
                yield "not the frozen pre-registration"
            if (r.get("contract"), r.get("start"), r.get("encoding")) != (self.contract, pre["start"], pre["encoding"]):
                yield "contract, start or encoding differs from the pre-registration"
        elif r.get("prereg") != pre or r.get("contract") != self.contract:
            yield "not the expected pre-registration or contract"
        if r.get("backend") != first.get("backend") or r.get("software") != first.get("software"):
            yield "backend, job or software differs within the run"
        if self.rule != "walk" and "DRAFT" in str(pre.get("status", "")) and r.get("backend", {}).get("kind") == "hardware":
            yield "hardware data recorded under a draft pre-registration"
        t = r.get("ticks")
        if self.rule == "subset":
            bk = r.get("backend")
            if isinstance(bk, dict) and bk.get("kind") == "hardware" and not all(
                    isinstance(bk.get(f), str) and bk.get(f) for f in ("name", "job", "calibration_blake2b")):
                yield "hardware record without device name, job id or calibration hash"
            if not isinstance(t, int) or t not in pre["ticks"]:
                yield "tick is not registered"
                return
        yield from measurement_errors(r, self.width(t, pre), pre)
        if self.rule == "all" and t not in pre["ticks"]:
            yield "tick is not registered"
        if self.extra is not None:
            yield from self.extra(r, r["ticks"], pre)

    def verify(self, records: list[Data], pre: Data, recompute: bool, calibration: bytes | None) -> list[str]:
        problems: list[str] = []
        parent = None
        first = records[0] if records else {}
        for i, r in enumerate(records):
            tag = f"record {i} (t={r.get('ticks')})"
            errors = list(self._errors(r, first, parent, pre))
            if recompute and not errors and self.score(r["raw_counts"], r["ticks"], pre) != r.get("result"):
                errors.append("result does not follow from the counts")
            problems.extend(f"{tag}: {error}" for error in errors)
            parent = r.get("record_hash")
        if calibration is not None and blake(calibration) != first.get("backend", {}).get("calibration_blake2b"):
            problems.append("calibration file does not match the hash in the records")
        if self.rule == "walk":
            ticks = sorted(int(r.get("ticks", -1)) for r in records)
            if ticks != pre["ticks"]:
                problems.append(f"run covers ticks {ticks}, pre-registered {pre['ticks']}")
        else:
            ordered = [r.get("ticks") for r in records]
            if ordered != pre["ticks"]:
                problems.append(f"run holds ticks {ordered}, pre-registered {pre['ticks']} in that order")
        return problems
```

SHA-256: `9e27389018b0bb9178d74f1294c0ca605fbff686c8a9a5a42924481479866f08`

## 3. Position-walk module

FILE: src/simtheory/quantum/record.py
```python
"""Position walk. Frozen v2 uses the first tick plus min_others."""

from __future__ import annotations

import json
from fractions import Fraction
from math import comb
from typing import Any

from simtheory.contracts import quantum_walk as qw
from simtheory.quantum import record_engine as E

from simtheory.quantum.record_engine import (
    _bits_ok as _bits_ok, blake as blake, canonical as canonical, record_hash as record_hash, splitmix64 as splitmix64,
)

SCHEMA = "simtheory.quantum_record/1"
CONTRACT = "CONTRACT_QuantumWalk_v0.1"

PREREG: dict[str, Any] = {
    "id": "hwalk-steps-grow-L-v2",
    "encoding": "steps-grow",
    "start": "L",
    "ticks": [3, 4, 5, 6, 7],
    "shots": 8192,
    "ratio": "1/2",
    "bootstrap": 1000,
    "quantile": "995/1000",
    "family": ("Bonferroni over the 5 circuits (1% false-pass budget per circuit, simultaneous 95%); the percentile "
               "bootstrap runs slightly liberal at the boundary (up to 1.3% at a nominal 99% bound), so the bound "
               "is taken at 99.5%, measured worst case 0.7% (experiments/quantum_bootstrap_coverage.py)"),
    "seed": 20261212,
    "min_others": 3,
    "device": "IBM Heron r2 or newer; Eagle-class devices excluded (the snapshot dry run fails there)",
    "policy": ("one job holding all circuits on the least busy eligible device at submission; a failed or cancelled "
               "job is logged and resubmitted unchanged; the first completed job is the result and is published "
               "whatever it shows; no mitigation, raw counts only"),
    "run_rule": "t=3 passes and at least 3 of t=4,5,6,7 pass",
}

# Replication 1 of the frozen test above (registered 2026-12-12 before any hardware time on a second device).
# PREREG v2 is unchanged: same circuits, shots, statistic, bound, seed and run rule. Only the device rule is
# narrowed, so that the second session cannot land on the device of the first run.
REPLICATION: dict[str, Any] = {
    "id": "hwalk-v2-replication-1",
    "of_prereg": "hwalk-steps-grow-L-v2",
    "of_prereg_hash": "e51d4ab6",   # first 8 hex digits; verify_replication checks the full hash in the records
    "first_run": {"device": "ibm_fez", "job": "dceq1vvamn1s73arur40",
                  "final_record_hash": "4af4d0e116f5e46cfb11988da3da4cc52242b7fdf635ce953e1d7c1d95ef89dd"},
    "exclude_devices": ["ibm_fez"],
    "device": ("the least busy operational IBM Heron r2 or newer device at submission, other than the excluded "
               "devices; if no such device is available nothing is submitted and the replication stays open"),
    "policy": ("one job holding all 15 circuits; no job of any kind on the chosen device beforehand; a failed or "
               "cancelled job is logged and resubmitted unchanged; the first completed job is the result and is "
               "published whatever it shows; no mitigation, raw counts only"),
    "verdict": ("REPLICATED if the run passes the PREREG v2 run rule (t=3 passes and at least 3 of t=4,5,6,7 "
                "pass); NOT REPLICATED otherwise. The number of circuits passing (0 to 5) is reported either way."),
    "reported_without_a_gate": ("per circuit: TV to quantum, TV to classical, S and its bound on both devices side "
                                "by side; two-qubit gate counts; readout fidelities. No claim is registered about "
                                "which device is better."),
    "claim_if_replicated": ("the pass is not specific to one device or one calibration session; still distribution "
                            "fidelity (level Q1) on 3 to 4 qubits, not coherence beyond it and not advantage"),
}


def replication_hash() -> str:
    return blake(canonical(REPLICATION))


def prereg_hash() -> str:
    return blake(canonical(PREREG))


def frac(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


# -- exact targets --------------------------------------------------------------------------
def quantum_target(ticks: int, start: str = "sym") -> dict[int, Fraction]:
    """Exact distribution of y = (x + t) / 2 from the integer contract."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    return {(x + ticks) // 2: p for x, p in w.distribution().items() if p}


def classical_target(ticks: int) -> dict[int, Fraction]:
    return {y: Fraction(comb(ticks, y), 2 ** ticks) for y in range(ticks + 1)}


def tv(counts: dict[int, int], target: dict[int, Fraction]) -> Fraction:
    """Total variation between an empirical histogram and an exact distribution, exactly."""
    n = sum(counts.values())
    keys = set(counts) | set(target)
    return Fraction(sum(abs(Fraction(counts.get(k, 0), n) - target.get(k, Fraction(0))) for k in keys)) / 2


# -- deterministic bootstrap ----------------------------------------------------------------
def bootstrap_upper(counts: dict[int, int], q: dict[int, Fraction], c: dict[int, Fraction],
                    ratio: Fraction, n_boot: int, quantile: Fraction, seed: int) -> Fraction:
    """One-sided upper bound of S = TV(p, q) - ratio * TV(p, c) by multinomial resampling.

    Draw k of resample b is outcome bisect(cum, (splitmix64(seed, b * n + k) * n) >> 64), so the
    stream is fixed by (seed, b, k) alone. Returns the ceil(quantile * n_boot)-th smallest S.
    """
    stats = []
    for boot in E.resamples(counts, n_boot, seed):
        stats.append(tv(boot, q) - ratio * tv(boot, c))
    stats.sort()
    idx = -(-quantile.numerator * n_boot // quantile.denominator) - 1
    return stats[idx]


def evaluate(counts: dict[int, int], ticks: int, start: str, prereg: dict[str, Any]) -> dict[str, Any]:
    q, c = quantum_target(ticks, start), classical_target(ticks)
    ratio, quant = Fraction(prereg["ratio"]), Fraction(prereg["quantile"])
    tq, tc = tv(counts, q), tv(counts, c)
    stat = tq - ratio * tc
    upper = bootstrap_upper(counts, q, c, ratio, prereg["bootstrap"], quant, prereg["seed"] + ticks)
    return {
        "tv_quantum": frac(tq),
        "tv_classical": frac(tc),
        "tv_quantum_vs_classical": frac(tv_exact(q, c)),
        "stat": frac(stat),
        "upper": frac(upper),
        "pass": upper < 0,
    }


def tv_exact(p: dict[int, Fraction], q: dict[int, Fraction]) -> Fraction:
    keys = set(p) | set(q)
    return Fraction(sum(abs(p.get(k, Fraction(0)) - q.get(k, Fraction(0))) for k in keys)) / 2


# -- counts in the record -------------------------------------------------------------------
def y_counts(raw: dict[str, int]) -> dict[int, int]:
    """Bitstrings as qiskit prints them (highest clbit first; clbit 0 = coin) -> counts of y."""
    out: dict[int, int] = {}
    for bits, n in raw.items():
        y = int(bits.replace(" ", ""), 2) >> 1
        out[y] = out.get(y, 0) + n
    return out


_ENGINE = E.Engine(SCHEMA, CONTRACT, "walk",
                   lambda raw, t, p: evaluate(y_counts(raw), t, p["start"], p),
                   lambda t, p: t.bit_length() + 1 if isinstance(t, int) else -1)


def build(ticks: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None) -> dict[str, Any]:
    return _ENGINE.build(ticks, raw_counts, backend, circuit, readout, parent,
                         PREREG if prereg is None else prereg, software)


def run_verdict(records: list[dict[str, Any]]) -> bool:
    return _ENGINE.run_verdict(records)


def verify(records: list[dict[str, Any]], recompute: bool = True,
           calibration: bytes | None = None) -> list[str]:
    """Return consistency errors. Counts alone cannot prove hardware origin."""
    return _ENGINE.verify(records, PREREG, recompute, calibration)


def verify_replication(records: list[dict[str, Any]], calibration: bytes | None = None) -> list[str]:
    """Re-check a replication run: verify() in full, plus the replication's own device rule.

    The records must be real hardware (never a snapshot), on a device outside REPLICATION["exclude_devices"],
    from a job other than the first run's, and must carry the hash of the registered REPLICATION.
    """
    problems = verify(records, calibration=calibration)
    for i, r in enumerate(records):
        b = r.get("backend", {})
        tag = f"record {i} (t={r.get('ticks')})"
        if b.get("kind") != "hardware":
            problems.append(f"{tag}: a replication must be a hardware run")
        if not all(isinstance(b.get(k), str) and b.get(k) for k in ("name", "job")):
            problems.append(f"{tag}: device name or job id missing")
        if b.get("name") in REPLICATION["exclude_devices"]:
            problems.append(f"{tag}: device {b.get('name')} is excluded by the replication rule")
        if b.get("job") == REPLICATION["first_run"]["job"]:
            problems.append(f"{tag}: this is the first run's job, not a replication")
        if b.get("replication") != {"id": REPLICATION["id"], "hash": replication_hash()}:
            problems.append(f"{tag}: records do not carry the registered replication")
        if not str(r.get("prereg_hash", "")).startswith(REPLICATION["of_prereg_hash"]):
            problems.append(f"{tag}: not the pre-registration this replication is of")
    return problems


def load(path: str) -> list[dict[str, Any]]:
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def dump(records: list[dict[str, Any]], path: str) -> None:
    with open(path, "w") as f:
        for r in records:
            f.write(json.dumps(r, sort_keys=True) + "\n")


def calibration_path(records_path: str) -> str:
    """Where the calibration snapshot of a run file is stored: <run>.calibration.json.gz next to <run>.jsonl.

    Never the same path string as the records file (aliases through links are not examined): a substring replace of ".jsonl" returned the input unchanged for a path
    without that suffix, and the calibration file then overwrote the records (Codex review of PR #28).
    """
    stem = records_path[: -len(".jsonl")] if records_path.endswith(".jsonl") else records_path
    return stem + ".calibration.json.gz"
```

SHA-256: `546a93e4875043079b10ca18163bae7a7a7fe02eaa2128d3a8bb44b2200b32a2`

## 4. Schwinger module

FILE: src/simtheory/quantum/schwinger_record.py
```python
"""Schwinger draft. Charge postselection precedes agreement and field tests."""

from __future__ import annotations

from fractions import Fraction
from typing import Any

from simtheory.contracts import schwinger as sw
from simtheory.quantum import record as R
from simtheory.quantum import record_engine as E

SCHEMA = "simtheory.schwinger_record/0-draft"
CONTRACT = "CONTRACT_Schwinger_v0.1 (draft)"

PREREG_DRAFT: dict[str, Any] = {
    "id": "schwinger-n4-draft1",
    "status": "DRAFT, not frozen: hardware submission is refused until a frozen version replaces this",
    "sites": 4,
    "triple": [40, 9, 41],
    "hop": 2,
    "mass": 1,
    "field": 2,
    "ticks": [2, 3, 4, 5, 6, 7],
    "field_ticks": [3, 4, 5, 6, 7],
    "shots": 8192,
    "postselect": "total charge 0",
    "max_discard": "1/2",
    "margin": "1/20",
    "ratio": "1/2",
    "bootstrap": 1000,
    "quantile": "1/1",
    "seed": 20261213,
    "family": ("the run passes only if all 11 tests pass (A at 6 ticks, B at 5), so a false run-level pass needs "
               "every test to pass, including whichever one is false; each test's bound is the largest of 1000 "
               "bootstrap resamples (expected false-pass rate 1/1001 if the bootstrap were exact; the measured "
               "rate at the boundary is in runs/2026-12-12_schwinger_plan.md); a statement about one tick alone "
               "carries that per-test rate, not a simultaneous one"),
    "device": "IBM Heron r2 or newer",
    "policy": ("one job holding all circuits on the least busy eligible device at submission; a failed or cancelled "
               "job is logged and resubmitted unchanged; the first completed job is the result and is published "
               "whatever it shows; no mitigation other than the registered charge postselection"),
    "run_rule": "every registered test passes",
}


def params_of(prereg: dict[str, Any]) -> sw.Params:
    a, b, c = prereg["triple"]
    return sw.Params(prereg["sites"], (a, b, c), prereg["hop"], prereg["mass"], prereg["field"])


def targets(tick: int, prereg: dict[str, Any]) -> tuple[dict[int, Fraction], dict[int, Fraction], Fraction]:
    """Exact (model distribution, field-free distribution, model density) at a tick, final diagonal dropped."""
    p = params_of(prereg)
    q = sw.run(tick, p, final_diagonal=False)
    f = sw.run(tick, p.free(), final_diagonal=False)
    return q.distribution(), f.distribution(), q.density()


def basis_counts(raw: dict[str, int]) -> dict[int, int]:
    """Bitstrings as qiskit prints them (highest qubit first) -> counts by basis index (qubit 0 = bit 0)."""
    out: dict[int, int] = {}
    for bits, n in raw.items():
        z = int(bits.replace(" ", ""), 2)
        out[z] = out.get(z, 0) + n
    return out


def _stats(counts: dict[int, int], sites: int, q: dict[int, Fraction], f: dict[int, Fraction], nu: Fraction,
           ratio: Fraction) -> tuple[Fraction, Fraction]:
    """(|density - exact|, S) on the charge-0 shots; (1, 1) if none were kept."""
    kept = {z: c for z, c in counts.items() if sw.charge(z, sites) == 0}
    if not kept:
        return Fraction(1), Fraction(1)
    return abs(sw.density_of_counts(kept, sites) - nu), R.tv(kept, q) - ratio * R.tv(kept, f)


def bootstrap_uppers(counts: dict[int, int], sites: int, q: dict[int, Fraction], f: dict[int, Fraction],
                     nu: Fraction, ratio: Fraction, n_boot: int, quantile: Fraction,
                     seed: int) -> tuple[Fraction, Fraction]:
    """Upper bounds of both statistics from the same resamples; stream as in record.bootstrap_upper."""
    devs, ss = [], []
    for boot in E.resamples(counts, n_boot, seed):
        d, s = _stats(boot, sites, q, f, nu, ratio)
        devs.append(d)
        ss.append(s)
    devs.sort()
    ss.sort()
    idx = -(-quantile.numerator * n_boot // quantile.denominator) - 1
    return devs[idx], ss[idx]


def evaluate(counts: dict[int, int], tick: int, prereg: dict[str, Any]) -> dict[str, Any]:
    sites = prereg["sites"]
    q, f, nu = targets(tick, prereg)
    ratio, quant = Fraction(prereg["ratio"]), Fraction(prereg["quantile"])
    total = sum(counts.values())
    kept = {z: c for z, c in counts.items() if sw.charge(z, sites) == 0}
    discard = 1 - Fraction(sum(kept.values()), total)
    dev, s = _stats(counts, sites, q, f, nu, ratio)
    dev_up, s_up = bootstrap_uppers(counts, sites, q, f, nu, ratio, prereg["bootstrap"], quant,
                                    prereg["seed"] + tick)
    usable = discard <= Fraction(prereg["max_discard"])
    pass_a = usable and dev_up < Fraction(prereg["margin"])
    field_tick = tick in prereg["field_ticks"]
    pass_b = usable and s_up < 0
    return {
        "discard": R.frac(discard),
        "density_raw": R.frac(sw.density_of_counts(counts, sites)),
        "density_kept": R.frac(sw.density_of_counts(kept, sites)) if kept else None,
        "density_exact": R.frac(nu),
        "density_free": R.frac(sum((p * sw.particles(z, sites) for z, p in f.items()), Fraction(0)) / sites),
        "deviation": R.frac(dev),
        "deviation_upper": R.frac(dev_up),
        "tv_model_vs_free": R.frac(R.tv_exact(q, f)),
        "stat": R.frac(s),
        "stat_upper": R.frac(s_up),
        "pass_agreement": pass_a,
        "pass_field": pass_b if field_tick else None,
        "pass": pass_a and (pass_b or not field_tick),
    }


_ENGINE = E.Engine(SCHEMA, CONTRACT, "all",
                   lambda raw, t, p: evaluate(basis_counts(raw), t, p),
                   lambda t, p: p["sites"])


def build(tick: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None) -> dict[str, Any]:
    return _ENGINE.build(tick, raw_counts, backend, circuit, readout, parent,
                         PREREG_DRAFT if prereg is None else prereg, software)


def run_verdict(records: list[dict[str, Any]]) -> bool:
    return _ENGINE.run_verdict(records)


def verify(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None, recompute: bool = True,
           calibration: bytes | None = None) -> list[str]:
    """Return consistency errors. Counts alone cannot prove hardware origin."""
    return _ENGINE.verify(records, PREREG_DRAFT if prereg is None else prereg, recompute, calibration)
```

SHA-256: `f287f0533786ef5dd9d12f72ac87b81d85bece285fe9bb6210fb236324e55a1f`

## 5. Momentum module

FILE: src/simtheory/quantum/momentum_record.py
```python
"""Momentum walk. Both bounds must pass at verdict ticks. Phase checks are diagnostic."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from simtheory.contracts import quantum_walk as qw
from simtheory.quantum import record as R
from simtheory.quantum import record_engine as E

SCHEMA = "simtheory.walk_momentum_record/1"
CONTRACT = "CONTRACT_QuantumWalk_v0.1"

PREREG: dict[str, Any] = {
    "id": "hwalk-momentum-L-v1",
    "status": "frozen 2026-12-13, before any hardware time",
    "encoding": "steps-grow, then Fourier transform of the register without swaps",
    "start": "L",
    "ticks": [2, 3, 4, 5, 6],
    "verdict_ticks": [2, 3, 4],
    "shots": 8192,
    "threshold": "1/2",
    "bootstrap": 1000,
    "bound": "contrast: smallest of the resamples; closeness: largest of the same resamples",
    "closeness": "TV(p, q) < TV(q, phase-erased) / 2",
    "seed": 20261214,
    "family": ("the run passes only if every verdict tick passes, so a false run-level pass needs every one of "
               "them to pass, including whichever is false; each bound is the smallest of 1000 resamples (expected "
               "false-pass rate 1/1001 if the bootstrap were exact; measured rate in the run note); ticks 5 and 6 "
               "are measured and published with the same test but do not enter the verdict: the snapshot dry runs "
               "put the loss of half the contrast near there, and where it falls on the device is the result"),
    "device": "IBM Heron r2 or newer",
    "policy": ("one job holding all circuits on the least busy eligible device at submission; a failed or cancelled "
               "job is logged and resubmitted unchanged; the first completed job is the result and is published "
               "whatever it shows; no mitigation, raw counts only"),
    "run_rule": "contrast lower bound above 1/2 and closeness upper bound below 0, at each of t = 2, 3 and 4",
}

# The first registration was used once: job dcfhibtorb1c738v7kug on ibm_kingston, 2026-12-13, registered
# verdict FAIL (closeness at t = 2; runs/2026-12-13_walk_momentum_ibm_kingston.md). It is closed: no second
# job may ever be recorded under its id. PREREG_V2 is a new registration: the same circuits, the same two
# tests and the same limits (nothing is loosened), a new bootstrap seed, a device other than the one that
# failed, and a phase check in the same job. It is a second attempt after a failure, and says so.
V1_HARDWARE = {"id": "hwalk-momentum-L-v1", "device": "ibm_kingston", "job": "dcfhibtorb1c738v7kug",
               "verdict": "FAIL (closeness at t = 2)",
               "final_record_hash": "23a18836d2f14c143a2a6c4da14a159a48df39042dec18a3ee3d628f25d23869"}

PREREG_V2: dict[str, Any] = {
    **{k: PREREG[k] for k in ("encoding", "start", "ticks", "verdict_ticks", "shots", "threshold", "bootstrap",
                              "bound", "closeness", "run_rule")},
    "id": "hwalk-momentum-L-v2",
    "status": "frozen 2026-12-14 (UTC), before any hardware time on this registration",
    "seed": 20261215,
    "after": V1_HARDWARE,
    "exclude_devices": ["ibm_kingston"],
    "device": ("the least busy operational IBM Heron r2 or newer device at submission, other than the excluded "
               "devices; if none is available nothing is submitted and the registration stays open"),
    "policy": ("one job holding all 20 circuits; no job of any kind on the chosen device beforehand; a failed or "
               "cancelled job is logged and resubmitted unchanged; the first completed job is the result and is "
               "published whatever it shows; no mitigation, raw counts only"),
    "phase_check": {
        "momenta": [1],
        "shots": 8192,
        "circuit": ("per walk circuit and per listed momentum k: the register qubits are prepared in the plane "
                    "wave of momentum k (Hadamard and one phase gate each), the same Fourier transform follows, "
                    "on the walk circuit's physical qubits; the ideal outcome is momentum k, coin L, with certainty"),
        "reported": ("per circuit: shots with the ideal outcome, shots with each register bit wrong, shots with "
                     "the coin wrong"),
        "role": ("a diagnostic, published whatever it shows; it does not enter the verdict and no threshold is "
                 "registered for it. It tests the measuring transform and the readout on the chosen qubits, not "
                 "the walk. It was added because the first run's failure at t = 2 was partly consistent, after "
                 "the fact, with one stray phase on a register qubit"),
    },
    "family": ("as hwalk-momentum-L-v1: the run passes only if every verdict tick passes both tests. This is the "
               "second hardware attempt at the same claim, after one registered failure; a pass here does not "
               "erase that failure, and the two runs are to be reported together: one of two devices passed"),
    "claim_if_pass": ("on this device and calibration the measured (momentum, coin) distribution at t = 2, 3, 4 is "
                      "within the registered distance of the contract's prediction and carries more than half of "
                      "the predicted interference; not a claim about every device, and not advantage"),
    "claim_if_fail": ("two registered failures on two devices: the circuits as compiled do not meet the registered "
                      "closeness on current hardware without mitigation; the contrast results are reported as they are"),
}


# -- exact numbers a + b*sqrt2 ----------------------------------------------------------------
@dataclass(frozen=True)
class Q2:
    """a + b*sqrt(2) with exact fractions; ordered exactly."""

    a: Fraction = Fraction(0)
    b: Fraction = Fraction(0)

    def __add__(self, o: Q2) -> Q2:
        return Q2(self.a + o.a, self.b + o.b)

    def __sub__(self, o: Q2) -> Q2:
        return Q2(self.a - o.a, self.b - o.b)

    def __mul__(self, o: Q2) -> Q2:
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    def scale(self, f: Fraction | int) -> Q2:
        return Q2(self.a * f, self.b * f)

    def inverse(self) -> Q2:
        n = self.a * self.a - 2 * self.b * self.b      # never 0 for a nonzero element: sqrt2 is irrational
        if n == 0:
            raise ZeroDivisionError("inverse of zero in Q(sqrt2)")
        return Q2(self.a / n, -self.b / n)

    def sign(self) -> int:
        sa, sb = (self.a > 0) - (self.a < 0), (self.b > 0) - (self.b < 0)
        if sa == sb or sb == 0:
            return sa
        if sa == 0:
            return sb
        return sa if self.a * self.a > 2 * self.b * self.b else sb     # opposite signs: larger square wins

    def __lt__(self, o: Q2) -> bool:
        return (self - o).sign() < 0

    def __gt__(self, o: Q2) -> bool:
        return (self - o).sign() > 0

    def text(self) -> list[str]:
        return [R.frac(self.a), R.frac(self.b)]

    def __float__(self) -> float:
        return float(self.a) + float(self.b) * 2 ** 0.5


ZERO = Q2()


def from_text(pair: list[str]) -> Q2:
    return Q2(Fraction(pair[0]), Fraction(pair[1]))


# -- exact targets --------------------------------------------------------------------------
def register_bits(ticks: int) -> int:
    return max(1, ticks.bit_length())


def _times_root(z: list[int], e: int) -> list[int]:
    """z * w^e in Z[w], w = exp(2 pi i / 8), w^4 = -1; z = z0 + z1 w + z2 w^2 + z3 w^3."""
    out = [0, 0, 0, 0]
    for i, v in enumerate(z):
        j = (i + e) % 8
        if j < 4:
            out[j] += v
        else:
            out[j - 4] -= v
    return out


def _norm2(z: list[int]) -> Q2:
    """|z|^2 for z in Z[w]: sum of squares + sqrt2 * (z0 z1 + z1 z2 + z2 z3 - z3 z0)."""
    return Q2(Fraction(sum(v * v for v in z)), Fraction(z[0] * z[1] + z[1] * z[2] + z[2] * z[3] - z[3] * z[0]))


def momentum_target(ticks: int, start: str = "L") -> dict[tuple[int, int], Q2]:
    """Exact q(k, c): probability of momentum k (0..N-1) and coin c (0 = L, 1 = R) after `ticks`."""
    left, right = ((1, 0), (0, 0)) if start == "L" else ((1, 0), (0, 1))
    w = qw.run(ticks, left, right)
    m = register_bits(ticks)
    n = 2 ** m
    step = 8 // n if n <= 8 else 0
    if not step:
        raise ValueError("registers above 3 qubits need roots of unity beyond the eighth")
    out: dict[tuple[int, int], Q2] = {}
    denom = n * (2 ** ticks) * w.n0
    for c in (0, 1):
        for k in range(n):
            acc = [0, 0, 0, 0]
            for x, amps in w.cells.items():
                y = (x + ticks) // 2
                re, im = amps[c]
                term = _times_root([re, 0, im, 0], (step * k * y) % 8)
                acc = [p + q for p, q in zip(acc, term)]
            out[(k, c)] = _norm2(acc).scale(Fraction(1, denom))
    return out


def dephased_target(q: dict[tuple[int, int], Q2]) -> dict[tuple[int, int], Q2]:
    """The rival: same coin weights, flat in k (no coherence between different y)."""
    n = len(q) // 2
    coin = {c: sum((q[(k, c)] for k in range(n)), ZERO) for c in (0, 1)}
    return {(k, c): coin[c].scale(Fraction(1, n)) for (k, c) in q}


def weights(ticks: int, start: str = "L") -> tuple[dict[tuple[int, int], Q2], Q2]:
    """(w, offset) with C(counts) = sum_o counts_o * w_o / shots - offset."""
    q = momentum_target(ticks, start)
    d = dephased_target(q)
    v = {o: q[o] - d[o] for o in q}
    norm = sum((x * x for x in v.values()), ZERO)
    if norm.sign() == 0:
        raise ValueError(f"t = {ticks}: the prediction has no interference in k; no contrast is defined")
    inv = norm.inverse()
    return {o: x * inv for o, x in v.items()}, sum((d[o] * v[o] for o in q), ZERO) * inv


def tv_q2(p: dict[tuple[int, int], Q2], q: dict[tuple[int, int], Q2]) -> Q2:
    acc = ZERO
    for o in q:
        x = p.get(o, ZERO) - q[o]
        acc = acc + x.scale(x.sign())
    return acc.scale(Fraction(1, 2))


def closeness(counts: dict[tuple[int, int], int], q: dict[tuple[int, int], Q2], half_gap: Q2) -> Q2:
    """K = TV(p, q) - half_gap, exactly; negative when the counts are close to the prediction."""
    n = sum(counts.values())
    return tv_q2({o: Q2(Fraction(c, n)) for o, c in counts.items()}, q) - half_gap


def contrast(counts: dict[tuple[int, int], int], w: dict[tuple[int, int], Q2], offset: Q2) -> Q2:
    n = sum(counts.values())
    return sum((w[o].scale(c) for o, c in counts.items()), ZERO).scale(Fraction(1, n)) - offset


# -- counts ---------------------------------------------------------------------------------
def kc_counts(raw: dict[str, int], ticks: int) -> dict[tuple[int, int], int]:
    """Bitstrings as qiskit prints them (highest clbit first; clbit 0 = coin) -> counts of (k, c).

    The circuit leaves out the Fourier transform's final swaps, so k is the register read bit-reversed.
    """
    m = register_bits(ticks)
    out: dict[tuple[int, int], int] = {}
    for bits, n in raw.items():
        z = int(bits.replace(" ", ""), 2)
        k = int(format(z >> 1, f"0{m}b")[::-1], 2)
        out[(k, z & 1)] = out.get((k, z & 1), 0) + n
    return out


def bootstrap_bounds(counts: dict[tuple[int, int], int], w: dict[tuple[int, int], Q2], offset: Q2,
                     q: dict[tuple[int, int], Q2], half_gap: Q2,
                     n_boot: int, seed: int) -> tuple[Q2, Q2]:
    """(smallest contrast, largest closeness) among n_boot multinomial resamples.

    Stream as in record.bootstrap_upper: draw k of resample b is fixed by (seed, b, k) alone.
    """
    low: Q2 | None = None
    high: Q2 | None = None
    for boot in E.resamples(counts, n_boot, seed):
        c, g = contrast(boot, w, offset), closeness(boot, q, half_gap)
        if low is None or c < low:
            low = c
        if high is None or g > high:
            high = g
    assert low is not None and high is not None
    return low, high


def evaluate(counts: dict[tuple[int, int], int], ticks: int, prereg: dict[str, Any]) -> dict[str, Any]:
    w, offset = weights(ticks, prereg["start"])
    q = momentum_target(ticks, prereg["start"])
    d = dephased_target(q)
    half_gap = tv_q2(d, q).scale(Fraction(1, 2))
    low, high = bootstrap_bounds(counts, w, offset, q, half_gap, prereg["bootstrap"], prereg["seed"] + ticks)
    pass_contrast = low > Q2(Fraction(prereg["threshold"]))
    pass_close = high < ZERO
    return {
        "contrast": contrast(counts, w, offset).text(),
        "contrast_lower": low.text(),
        "tv_prediction": tv_q2({o: Q2(Fraction(c, sum(counts.values()))) for o, c in counts.items()}, q).text(),
        "tv_limit": half_gap.text(),
        "closeness_upper": high.text(),
        "coherent": low > ZERO,
        "pass_contrast": pass_contrast,
        "pass_closeness": pass_close,
        "pass": pass_contrast and pass_close,
    }


def phase_result(raw: dict[str, int], ticks: int, k: int) -> dict[str, Any]:
    """Counts of the phase check for momentum k: ideal outcome, each register bit wrong, coin wrong."""
    m = register_bits(ticks)
    hit, coin_wrong, bit_wrong = 0, 0, [0] * m
    for (got, c), n in kc_counts(raw, ticks).items():
        hit += n if (got, c) == (k, 0) else 0
        coin_wrong += n if c else 0
        for j in range(m):
            bit_wrong[j] += n if (got ^ k) >> j & 1 else 0
    return {"momentum": k, "shots": sum(raw.values()), "ideal_outcome": hit,
            "momentum_bit_wrong": bit_wrong, "coin_wrong": coin_wrong}


def build_phase_check(ticks: int, prereg: dict[str, Any], raws: list[dict[str, int]],
                      circuits: list[dict[str, Any]]) -> dict[str, Any]:
    """The phase-check part of a record: raw counts, circuit texts and the counts read from them."""
    ks = prereg["phase_check"]["momenta"]
    return {"raw_counts": [dict(sorted(r.items())) for r in raws], "circuits": circuits,
            "result": [phase_result(r, ticks, k) for r, k in zip(raws, ks, strict=True)]}


# The second registration was used once as well: job dcfjinlorb1c738va6h0 on ibm_fez, 2026-12-14, registered
# verdict PASS (runs/2026-12-14_walk_momentum_v2_ibm_fez.md). Both ids are closed; a further job needs a new one.
V2_HARDWARE = {"id": "hwalk-momentum-L-v2", "device": "ibm_fez", "job": "dcfjinlorb1c738va6h0",
               "verdict": "PASS (t = 2, 3, 4)",
               "final_record_hash": "db033856551f29f1b3707ba1cdcd24ec97f89c99a90f420709333b02ef61bf12"}
_CLOSED_JOBS = {V1_HARDWARE["job"]: V1_HARDWARE["id"], V2_HARDWARE["job"]: V2_HARDWARE["id"]}


def _phase_check_problems(r: dict[str, Any], t: int, prereg: dict[str, Any]) -> list[str]:
    spec = prereg.get("phase_check")
    pc = r.get("phase_check")
    if spec is None:
        return [] if pc is None else ["phase check recorded under a registration that has none"]
    if not isinstance(pc, dict):
        return ["the registered phase check is missing"]
    ks, width = spec["momenta"], register_bits(t) + 1
    raws, circs = pc.get("raw_counts"), pc.get("circuits")
    if not (isinstance(raws, list) and isinstance(circs, list) and len(raws) == len(circs) == len(ks)):
        return ["phase check does not hold one circuit per registered momentum"]
    out = []
    for k, raw, circ in zip(ks, raws, circs):
        if not R._bits_ok(raw, width) or sum(raw.values()) != spec["shots"]:
            out.append(f"phase check k={k}: counts are not {width}-bit strings summing to the registered shots")
            continue
        if not isinstance(circ, dict) or circ.get("momentum") != k:
            out.append(f"phase check k={k}: circuit entry missing or for another momentum")
            continue
        out.extend(f"phase check k={k}: {msg}" for msg in E.circuit_errors(circ))
        if circ.get("initial_physical_qubits") != r.get("circuit", {}).get("physical_qubits"):
            out.append(f"phase check k={k}: not laid out on this walk circuit's physical qubits")
    if not out and pc.get("result") != [phase_result(raw, t, k) for raw, k in zip(raws, ks)]:
        out.append("phase check result does not follow from its counts")
    return out


def _extra(r: E.Data, t: int, prereg: E.Data) -> list[str]:
    out = _phase_check_problems(r, t, prereg)
    bk = r.get("backend")
    if isinstance(bk, dict) and bk.get("kind") == "hardware":
        if bk.get("name") in prereg.get("exclude_devices", []):
            out.append(f"device {bk.get('name')} is excluded by this registration")
        if bk.get("job") in _CLOSED_JOBS and prereg.get("id") != _CLOSED_JOBS[str(bk.get("job"))]:
            out.append("this job belongs to another registration")
    return out


_ENGINE = E.Engine(SCHEMA, CONTRACT, "subset",
                   lambda raw, t, p: evaluate(kc_counts(raw, t), t, p),
                   lambda t, p: register_bits(t) + 1, _extra)


def build(ticks: int, raw_counts: dict[str, int], backend: dict[str, Any], circuit: dict[str, Any],
          readout: dict[str, Any], parent: str | None, prereg: dict[str, Any] | None = None,
          software: dict[str, str] | None = None, phase_check: dict[str, Any] | None = None) -> dict[str, Any]:
    return _ENGINE.build(ticks, raw_counts, backend, circuit, readout, parent,
                         PREREG if prereg is None else prereg, software, phase_check)


def run_verdict(records: list[dict[str, Any]]) -> bool:
    return _ENGINE.run_verdict(records)


def verify(records: list[dict[str, Any]], prereg: dict[str, Any] | None = None, recompute: bool = True,
           calibration: bytes | None = None) -> list[str]:
    """Return consistency errors. Counts alone cannot prove hardware origin."""
    return _ENGINE.verify(records, PREREG if prereg is None else prereg, recompute, calibration)
```

SHA-256: `428601fd449c727bcbcf7bf36c5bd85b6a0310349200aeee7f632ec7495c2ad0`

## 6. Private-copy mutation tests

FILE: tests/test_record_mutations.py
```python
"""Each private engine must pass its characterization row before the edit kills it."""

import importlib.util
import sys
from dataclasses import fields
from pathlib import Path

import pytest
import test_record_characterization as cases

from simtheory.quantum import record_engine

MUTANTS = [
    ("accept_zero", "v > 0", "v >= 0", cases.S, "zero"),
    ("skip_parent", 'r.get("parent") != parent', "False", cases.M, "header"),
    ("strict_quorum", ">= need", "> need", cases.W, "valid"),
    ("trust_result", "if recompute and not errors", "if False and not errors", cases.S, "result"),
    ("shift_stream", "seed, base + k", "seed, base + k + 1", cases.M, "valid"),
]


@pytest.mark.parametrize("label,old,new,mod,case", MUTANTS, ids=[m[0] for m in MUTANTS])
def test_mutation(label, old, new, mod, case, tmp_path):
    source = Path(record_engine.__file__).read_text(encoding="utf-8")
    assert source.count(old) == 1 and old != new
    row = next(r for r in cases.ROWS if r[:2] == (mod, case))
    for control in (True, False):
        name = label + ("_control" if control else "_mutant")
        path = tmp_path / (name + ".py")
        path.write_text(source if control else source.replace(old, new, 1), encoding="utf-8")
        spec = importlib.util.spec_from_file_location(name, path)
        assert spec and spec.loader
        copy = importlib.util.module_from_spec(spec)
        with pytest.MonkeyPatch.context() as patch:
            patch.setitem(sys.modules, name, copy)
            spec.loader.exec_module(copy)
            config = {f.name: getattr(mod._ENGINE, f.name) for f in fields(mod._ENGINE)}
            patch.setattr(mod, "E", copy)
            patch.setattr(mod, "_ENGINE", copy.Engine(**config))
            if control:
                cases.test_record(*row, patch)
            else:
                with pytest.raises(AssertionError):
                    cases.test_record(*row, patch)
```

SHA-256: `6a53adf0a445ebc87793d50692bb66a7ea4942bb421507fa0d000bfc78d84e0d`

---

## 7. Actual execution output

### A. Characterization against unchanged source

I completed and ran the characterization test before writing the shared engine or modifying any production module. The source-tree diff was empty.

```bash
git rev-parse HEAD
git diff --exit-code -- src
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_record_characterization.py
```

```text
42dc2aaf09a420703f151b3ffed6d790cb313003
...............................................                          [100%]
47 passed in 0.31s
```

During test development, two initial attempts exposed incorrect assumptions in my ordering fixture. I corrected the fixture against the original implementation before taking the passing baseline.

### B. Post-refactor acceptance suite

I combined both briefs' test lists into one invocation. I used eight pytest-xdist workers because the committed bootstrap replays are computationally expensive. The test runner was installed in the execution environment only. No project dependencies changed.

```bash
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTEST_ADDOPTS="-p xdist.plugin -n 8 --dist=worksteal"
export OPENBLAS_NUM_THREADS=1

python -m pytest -q \
  tests/test_record_characterization.py \
  tests/test_quantum_record*.py \
  tests/test_schwinger_record*.py \
  tests/test_momentum_record*.py \
  tests/test_schwinger.py \
  tests/test_momentum_circuit.py \
  tests/test_experiments_import.py \
  tests/test_docs_match.py
```

```text
bringing up nodes...
bringing up nodes...

........................................................................ [ 41%]
........................................................................ [ 83%]
.............................                                            [100%]
173 passed in 448.20s (0:07:28)
```

There were no skips. The checkout included the historical archive commit needed by the documentation tests.

### C. Mutation suite

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -v tests/test_record_mutations.py
```

```text
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0 -- /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python
cachedir: .pytest_cache
rootdir: /workspace/scratch/845339317307
configfile: pyproject.toml
collecting ... collected 5 items

tests/test_record_mutations.py::test_mutation[accept_zero] PASSED        [ 20%]
tests/test_record_mutations.py::test_mutation[skip_parent] PASSED        [ 40%]
tests/test_record_mutations.py::test_mutation[strict_quorum] PASSED      [ 60%]
tests/test_record_mutations.py::test_mutation[trust_result] PASSED      [ 80%]
tests/test_record_mutations.py::test_mutation[shift_stream] PASSED       [100%]

============================== 5 passed in 0.33s ===============================
```

Each test loads an unchanged private copy first, runs the characterization assertion, loads an independently edited copy, and requires the same assertion to fail.

| Mutant | Defect introduced | Characterization killer | Control | Mutant |
|---|---|---|---|---|
| `accept_zero` | Accept zero-valued counts | Schwinger `zero` | Pass | Killed |
| `skip_parent` | Ignore broken parent links | Momentum `header` | Pass | Killed |
| `strict_quorum` | Change inclusive quorum to exclusive | Walk `valid` | Pass | Killed |
| `trust_result` | Disable result recomputation | Schwinger `result` | Pass | Killed |
| `shift_stream` | Advance every bootstrap counter by one | Momentum `valid` | Pass | Killed |

**Mutation score for the specified set is 100%.**

### D. Ruff and mypy

```bash
ruff check src tests
mypy src
```

```text
All checks passed!
Success: no issues found in 42 source files
```

I also ran repository-wide Ruff.

```bash
ruff check
```

```text
All checks passed!
```

### E. Additional differential verification

I loaded the original three modules independently and compared their public function signatures with the rewritten modules. I also substituted malformed values into the first record of each archived run and compared verification results, including exception types and messages.

Actual output:

```text
record 21 public function signatures matched, 512 malformed-record outcomes matched
schwinger_record 8 public function signatures matched, 224 malformed-record outcomes matched
momentum_record 17 public function signatures matched, 816 malformed-record outcomes matched
```

These differential checks used `recompute=False` to concentrate on validation behavior. The characterization and committed-run tests exercised full recomputation separately.

### F. Full archival reconstruction

As an additional acceptance check, I rebuilt every committed quantum JSONL record from its stored raw counts, circuit, backend, readout, registration and software metadata. Each reconstructed parent came from the preceding rebuilt record. Momentum v2 phase results were regenerated from their raw diagnostic counts.

The checks asserted canonical record equality, complete JSONL byte equality and matching run verdicts.

Actual successful output from the two reconstruction passes:

```text
2026-12-12_fake_fez.jsonl 5 True
2026-12-12_fake_torino.jsonl 5 True
2026-12-12_ibm_fez.jsonl 5 True
2026-12-12_schwinger_fake_fez.jsonl 6 True
2026-12-12_schwinger_fake_torino.jsonl 6 True
2026-12-13_ibm_kingston.jsonl 5 True
2026-12-13_walk_momentum_fake_fez.jsonl 5 True
2026-12-13_walk_momentum_fake_torino.jsonl 5 True
2026-12-13_walk_momentum_ibm.jsonl 5 False
2026-12-14_walk_momentum_v2_fake_fez.jsonl 5 True
2026-12-14_walk_momentum_v2_fake_marrakesh.jsonl 5 True
2026-12-14_walk_momentum_v2_fake_torino.jsonl 5 True
2026-12-14_walk_momentum_v2_ibm.jsonl 5 True
```

The final column is the scientific run verdict. The `False` is the correctly preserved registered momentum v1 hardware failure.

**Archive detail:** The initial reconstruction encountered a five-byte discrepancy in `2026-12-13_ibm_kingston.jsonl`. That file contains five CRLF endings. Its canonical record bytes already matched. Repeating the JSONL comparison with its original CRLF endings reproduced the file exactly. The other twelve files use LF. No archive was rewritten.

---

## 8. Design note

The shared engine owns the operations whose semantics must remain identical across all three experiments.

| Responsibility | Owner |
|---|---|
| Canonical JSON and BLAKE2b-256 | Shared engine |
| Record assembly and parent chaining | Shared engine |
| SplitMix64 and multinomial resampling | Shared engine |
| Count validation and shot totals | Shared engine |
| Circuit text and readout checks | Shared engine |
| Registration and calibration consistency | Shared engine |
| Ordered diagnostic production | Shared engine |
| Run-level aggregation | Shared engine |
| Exact target distributions | Experiment modules |
| Outcome decoding | Experiment modules |
| Statistical thresholds and bound selection | Experiment modules |
| Replication policy | Position-walk module |
| Phase diagnostics and closed-job policy | Momentum module |

### Engine API

```python
Engine(
    schema,
    contract,
    rule,
    score,
    width,
    extra=None,
)
```

The frozen configuration selects one of three aggregation rules and supplies experiment-specific callbacks.

- `score(raw, ticks, prereg)` decodes counts and computes the complete statistical result.
- `width(ticks, prereg)` supplies the expected measurement width.
- `extra(record, ticks, prereg)` supplies additional experiment-specific diagnostics.
- `build(...)` constructs and hashes the record.
- `verify(...)` checks the chain and optionally recomputes the result.
- `run_verdict(...)` evaluates the registered run rule.

The public modules retain their original signatures, including the Schwinger singular `tick` argument, the walk's frozen verification interface and momentum's optional `phase_check`.

The engine imports only the Python standard library. Its resampling iterator supports integer and tuple outcomes, retains sorted-key sampling and preserves the original counter sequence. Exact rational arithmetic and momentum's quadratic-number arithmetic remain in the experiment modules.

I shortened the original module-level explanatory docstrings during extraction. Registration dictionaries, statistical formulas, circuit identifiers and registered constants remain unchanged.

---

## 9. Preserved behavioral differences

These deserve attention in a future compatibility-breaking revision. I deliberately retained them here.

| Existing behavior | Treatment |
|---|---|
| Walk verification sorts observed ticks before comparison. | Preserved and characterized. |
| Schwinger and momentum require ticks in registration order. | Preserved and characterized. |
| Momentum immediately stops per-record validation after rejecting an unregistered tick. | Preserved and characterized. |
| Schwinger checks registration after measurement validation. | Preserved and characterized. |
| Walk checks tick coverage at run level without a separate per-record registration rejection. | Preserved and characterized. |
| Walk accepts truthy stored pass values during aggregation. Schwinger and momentum require literal `True`. | Preserved and characterized. |
| Python `True` qualifies as a positive integer count under the existing validator. | Preserved and characterized. |
| Momentum phase diagnostics are checked even when `recompute=False`. | Preserved and characterized. |
| Ordinary walk verification does not enforce the replication device policy. | Preserved through the separate replication verifier. |
| Some malformed container types can produce exceptions during verification. | Preserved in the differential checks. |

The boolean-count behavior and inconsistent malformed-input handling are the two issues I would prioritize in a separately authorized hardening change.

---

## 10. Line counts

Measured with `wc -l`.

| File | Before | After | Change |
|---|---:|---:|---:|
| `record.py` | 346 | 209 | −137 |
| `schwinger_record.py` | 248 | 142 | −106 |
| `momentum_record.py` | 501 | 365 | −136 |
| `record_engine.py` | 0 | 174 | +174 |
| **Production total** | **1,095** | **890** | **−205** |
| `test_record_characterization.py` | 0 | 231 | +231 |
| `test_record_mutations.py` | 0 | 44 | +44 |
| **Total including new tests** | **1,095** | **1,165** | **+70** |

Production source decreased by **18.7%**. Some of that reduction comes from shorter documentation. The architectural improvement is the removal of three independently maintained record-building, verification and sampling paths.

---

## 11. Scores

| Category | Score | Assessment |
|---|---:|---|
| Engine correctness | **9.6/10** | All archived records reproduced, all requested regression tests passed, and all tested public signatures and malformed-input outcomes matched. |
| Test strength | **9.3/10** | Pre-refactor snapshots, exact diagnostic assertions, five controlled mutants, historical hardware replays and additional differential checks. Broader automated mutation coverage would raise confidence further. |
| Whole-repository engineering quality | **8.6/10** | The shared engine addresses a substantial duplication finding while retaining reproducibility. Remaining concerns include permissive input validation, dictionary-heavy interfaces and expensive integration tests. |

The whole-repository score is an engineering judgment informed by this task and the supplied audit baseline. I did not conduct a fresh exhaustive audit of every subsystem or run the entire unrelated test suite.

**Recommendation to Claude: accept for integration after checking the six pasted file hashes.** The requested compatibility suite passed, the historical scientific verdicts survived reconstruction, and no registered number, golden file, run artifact, Go source or C source was changed. No remote commit or pull request was created.
