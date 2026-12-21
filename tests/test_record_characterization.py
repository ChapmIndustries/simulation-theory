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
