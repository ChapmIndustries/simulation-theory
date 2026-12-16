**PART 3 of 3**

FILE: tests/test_qblock_registration.py
```python
"""Tests for chain-5 registration record (schedule-grinding remedy)."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from simtheory.ledger import H
from simtheory.quantum import qblock as qb
from simtheory.quantum import qblock_chain5 as c5
from simtheory.quantum import qblock_registration as regmod

ROOT = Path(__file__).resolve().parents[1]


def _id(s: str) -> bytes:
    return hashlib.blake2b(s.encode(), digest_size=32).digest()


def _pulse(i: int) -> bytes:
    return hashlib.blake2b(i.to_bytes(8, "little"), digest_size=64, person=b"test-pulse").digest()


def make_reg(
    start: int = 1000,
    stride: int = 1,
    horizon: int = 10,
    anchor_index: int = 999,
    experiment: str = "exp1",
    beacon: str = "beac1",
    genesis: bytes | None = None,
) -> regmod.Registration:
    ghash = genesis if genesis is not None else _id("genesis")
    return regmod.Registration(
        _id(experiment),
        _id(beacon),
        ghash,
        start,
        stride,
        horizon,
        anchor_index,
        _pulse(anchor_index),
    )


def lookup_ok(index: int) -> bytes:
    return _pulse(index)


# ----- construction and canonical -----


def test_to_from_bytes_roundtrip() -> None:
    r = make_reg()
    assert regmod.Registration.from_bytes(r.to_bytes()) == r


def test_hash_personalisation() -> None:
    r = make_reg()
    assert r.hash() == H(regmod.P_REG5, r.to_bytes())
    assert len(regmod.P_REG5) <= 16


def test_wrong_magic_rejected() -> None:
    data = bytearray(make_reg().to_bytes())
    data[:4] = b"XXXX"
    with pytest.raises(regmod.Reject) as ei:
        regmod.Registration.from_bytes(bytes(data))
    assert ei.value.code == regmod.R_MAGIC


def test_wrong_version_rejected() -> None:
    data = bytearray(make_reg().to_bytes())
    data[4:8] = (2).to_bytes(4, "little")
    with pytest.raises(regmod.Reject) as ei:
        regmod.Registration.from_bytes(bytes(data))
    assert ei.value.code == regmod.R_VERSION


def test_trailing_bytes_rejected() -> None:
    data = make_reg().to_bytes() + b"\x00"
    with pytest.raises(regmod.Reject) as ei:
        regmod.Registration.from_bytes(data)
    assert ei.value.code == regmod.R_LENGTH


def test_truncated_rejected() -> None:
    data = make_reg().to_bytes()[:-1]
    with pytest.raises(regmod.Reject) as ei:
        regmod.Registration.from_bytes(data)
    assert ei.value.code == regmod.R_LENGTH


def test_non_canonical_rejected() -> None:
    # Construct a byte string that unpacks to an out-of-range stride (0)
    data = bytearray(make_reg().to_bytes())
    # stride is at offset 4+4+32+32+32+8 = 112, 8 bytes
    data[112:120] = (0).to_bytes(8, "little")
    with pytest.raises(regmod.Reject) as ei:
        regmod.Registration.from_bytes(bytes(data))
    assert ei.value.code == regmod.R_CANONICAL


# ----- check_registration rejects -----


def test_check_ok() -> None:
    r = make_reg()
    regmod.check_registration(r, lookup_ok, 999)


def test_anchor_value_mismatch() -> None:
    r = make_reg()

    def bad_lookup(i: int) -> bytes:
        return b"\xff" * 64

    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, bad_lookup, 999)
    assert ei.value.code == regmod.R_ANCHOR


def test_anchor_lookup_raises() -> None:
    r = make_reg()

    def bad_lookup(i: int) -> bytes:
        raise KeyError("gone")

    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, bad_lookup, 999)
    assert ei.value.code == regmod.R_ANCHOR


def test_anchor_index_newer_than_published() -> None:
    r = make_reg(anchor_index=1000)
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, 999)
    assert ei.value.code == regmod.R_ANCHOR


def test_published_exactly_first_selecting_rejected() -> None:
    # first = start + stride = 1000 + 1 = 1001
    r = make_reg(start=1000, stride=1)
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, 1001)
    assert ei.value.code == regmod.R_PUBLISHED


def test_published_after_first_selecting_rejected() -> None:
    r = make_reg(start=1000, stride=1)
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, 1002)
    assert ei.value.code == regmod.R_PUBLISHED


def test_published_just_before_first_selecting_ok() -> None:
    r = make_reg(start=1000, stride=1, anchor_index=1000)
    regmod.check_registration(r, lookup_ok, 1000)  # 1000 < 1001


def test_start_pulse_negative_rejected() -> None:
    with pytest.raises(ValueError):
        make_reg(start=-1)


def test_stride_zero_rejected() -> None:
    with pytest.raises(ValueError):
        make_reg(stride=0)


def test_horizon_zero_rejected() -> None:
    with pytest.raises(ValueError):
        make_reg(horizon=0)


def test_start_pulse_too_large_rejected() -> None:
    with pytest.raises(ValueError):
        make_reg(start=2**64)


def test_published_out_of_range() -> None:
    r = make_reg()
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, -1)
    assert ei.value.code == regmod.R_RANGE


def test_first_selecting_overflow() -> None:
    # start near max, stride large
    r = make_reg(start=2**64 - 5, stride=10, horizon=1, anchor_index=0)
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, 0)
    assert ei.value.code == regmod.R_RANGE


# ----- open_registered_chain -----


def test_open_ok() -> None:
    # Need a real genesis
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r = make_reg(genesis=g.hash(), start=1000, stride=1, horizon=5, anchor_index=999)
    rc = regmod.open_registered_chain(r, g, m, lookup_ok, 999)
    assert rc.quantum_height == 0
    assert rc.chain.start_pulse == 1000


def test_open_wrong_genesis_hash() -> None:
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r = make_reg(genesis=_id("wrong"), start=1000, stride=1, horizon=5, anchor_index=999)
    with pytest.raises(regmod.Reject) as ei:
        regmod.open_registered_chain(r, g, m, lookup_ok, 999)
    assert ei.value.code == regmod.R_GENESIS


def test_horizon_exactly_reached_blocks_next() -> None:
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r = make_reg(genesis=g.hash(), start=1000, stride=1, horizon=1, anchor_index=999)
    rc = regmod.open_registered_chain(r, g, m, lookup_ok, 999)
    rc = rc.append_fail()
    assert rc.quantum_height == 1
    with pytest.raises(regmod.Reject) as ei:
        rc.append_fail()
    assert ei.value.code == regmod.R_HORIZON


def test_horizon_plus_one_blocked() -> None:
    # already covered; explicit
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r = make_reg(genesis=g.hash(), start=1000, stride=1, horizon=2, anchor_index=999)
    rc = regmod.open_registered_chain(r, g, m, lookup_ok, 999)
    rc = rc.append_fail()
    rc = rc.append_fail()
    assert rc.quantum_height == 2
    with pytest.raises(regmod.Reject) as ei:
        rc.append_fail()
    assert ei.value.code == regmod.R_HORIZON


# ----- RegistrationBook -----


def test_book_add_and_get() -> None:
    book = regmod.RegistrationBook()
    r = make_reg()
    book.add(r)
    assert book.get(r.experiment_id) == r


def test_book_identical_readd_silent() -> None:
    book = regmod.RegistrationBook()
    r = make_reg()
    book.add(r)
    book.add(r)  # silent
    assert book.get(r.experiment_id) == r


def test_book_conflict_raises() -> None:
    book = regmod.RegistrationBook()
    r1 = make_reg(experiment="exp1", start=1000)
    r2 = make_reg(experiment="exp1", start=1001)
    book.add(r1)
    with pytest.raises(regmod.Reject) as ei:
        book.add(r2)
    assert ei.value.code == regmod.R_CONFLICT


def test_book_different_experiment_ok() -> None:
    book = regmod.RegistrationBook()
    r1 = make_reg(experiment="exp1")
    r2 = make_reg(experiment="exp2")
    book.add(r1)
    book.add(r2)
    assert book.get(r1.experiment_id) is not None
    assert book.get(r2.experiment_id) is not None


# ----- more field-specific -----


def test_beacon_id_mismatch_still_ok_if_not_checked() -> None:
    # beacon_id is not validated against anything in check_registration (trusted separately)
    r = make_reg(beacon="other")
    regmod.check_registration(r, lookup_ok, 999)


def test_experiment_id_length_enforced_on_to_bytes() -> None:
    with pytest.raises(ValueError):
        regmod.Registration(b"short", _id("b"), _id("g"), 1, 1, 1, 0, _pulse(0)).to_bytes()


def test_anchor_value_short_rejected_on_to_bytes() -> None:
    with pytest.raises(ValueError):
        regmod.Registration(_id("e"), _id("b"), _id("g"), 1, 1, 1, 0, b"short").to_bytes()


def test_stride_one_boundary() -> None:
    r = make_reg(start=500, stride=1, anchor_index=500)
    regmod.check_registration(r, lookup_ok, 500)  # 500 < 501


def test_large_horizon_ok() -> None:
    r = make_reg(horizon=1000)
    regmod.check_registration(r, lookup_ok, 999)


def test_anchor_equals_published_ok() -> None:
    r = make_reg(anchor_index=999)
    regmod.check_registration(r, lookup_ok, 999)


def test_anchor_zero_ok() -> None:
    r = make_reg(anchor_index=0, start=100)
    regmod.check_registration(r, lookup_ok, 50)


def test_from_bytes_then_check() -> None:
    r = make_reg()
    r2 = regmod.Registration.from_bytes(r.to_bytes())
    regmod.check_registration(r2, lookup_ok, 999)


def test_hash_differs_for_different_schedule() -> None:
    a = make_reg(start=1000)
    b = make_reg(start=1001)
    assert a.hash() != b.hash()


def test_open_then_append_fail_advances() -> None:
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r = make_reg(genesis=g.hash(), horizon=3, anchor_index=999)
    rc = regmod.open_registered_chain(r, g, m, lookup_ok, 999)
    rc = rc.append_fail()
    assert rc.quantum_height == 1
    assert rc.basis != qb.VACUUM


def test_registration_does_not_change_successor() -> None:
    # The registration does not alter the forced successor; it only gates opening.
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r = make_reg(genesis=g.hash(), start=1000, stride=1, horizon=1, anchor_index=999)
    rc = regmod.open_registered_chain(r, g, m, lookup_ok, 999)
    forced = c5.forced_successor5(_pulse(1001), qb.VACUUM, 1)
    after = rc.append_fail()
    assert after.basis == forced


# ----- registration-qualified identity (P1-C5-08) -----


def test_different_registrations_have_different_tips() -> None:
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r1 = make_reg(genesis=g.hash(), beacon="beacA", start=1000, stride=1, horizon=5, anchor_index=999)
    r2 = make_reg(genesis=g.hash(), beacon="beacB", start=1000, stride=1, horizon=5, anchor_index=999)
    rc1 = regmod.open_registered_chain(r1, g, m, lookup_ok, 999)
    rc2 = regmod.open_registered_chain(r2, g, m, lookup_ok, 999)
    assert rc1.chain_tip != rc2.chain_tip
    # after one step still different
    rc1 = rc1.append_fail()
    rc2 = rc2.append_fail()
    assert rc1.chain_tip != rc2.chain_tip


def test_record_from_one_registration_rejected_by_other_with_parent() -> None:
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    r1 = make_reg(genesis=g.hash(), beacon="beacA", start=1000, stride=1, horizon=5, anchor_index=999)
    r2 = make_reg(genesis=g.hash(), beacon="beacB", start=1000, stride=1, horizon=5, anchor_index=999)
    rc1 = regmod.open_registered_chain(r1, g, m, lookup_ok, 999)
    rc2 = regmod.open_registered_chain(r2, g, m, lookup_ok, 999)
    sel = rc1.chain.sel(1)
    pulse = lookup_ok(sel)
    forced = c5.forced_successor5(pulse, qb.VACUUM, 1)
    outer = c5.FailRec(rc1.chain_tip, 1, sel, pulse, 0, forced).to_bytes()
    with pytest.raises(c5.Reject) as ei:
        rc2.append(outer)
    assert ei.value.code == c5.R_PARENT


def test_horizon_does_not_fit_rejected() -> None:
    r = make_reg(start=2**64 - 10, stride=1, horizon=20)
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, 0)
    assert ei.value.code == regmod.R_RANGE


def test_unregistered_tips_unchanged() -> None:
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("demo", ROOT / "experiments" / "quantum_block_demo.py")
    assert spec and spec.loader
    demo = importlib.util.module_from_spec(spec)
    sys.modules["demo"] = demo
    spec.loader.exec_module(demo)
    g, m = demo.setup()
    unreg = c5.Chain5.start(g, m, lookup_ok, 1000, 1)
    # golden expectation is preserved by not touching Chain5.start
    assert unreg.chain_tip == H(c5.P_START5, g.hash() + (1000).to_bytes(8, "little") + (1).to_bytes(8, "little"))
```

**Deliverable 3: try to break the rewrite**

I read the current `qblock_chain5.py` against CONTRACT_QuantumBlock v0.6 section 3.0 line by line (admission order, single beacon lookup, original-byte tip, first-failure reject identifiers, typed builders vs byte path).

No disagreements that produce a runnable counterexample were found:

- Tips are always `H(P_*, original_bytes)` (or the registration-bound start tip). Different accepted byte strings produce different tips (collision resistance of the hash).
- Exactly one beacon lookup per admission: typed builders (`append_reveal` / `append_fail`) look up once then call `_admit` with the resolved pulse; the byte path looks up once inside `_admit`.
- Reject identifiers follow the first-failure order in 3.0 (format/kind, height, horizon for registered, parent, select-index, beacon match, then kind-specific). Compound mutations hit the earliest rule.
- Typed builders and the byte path are consistent: builders produce the exact bytes that the byte path would accept or reject for the same inputs.

Unregistered chain 5 is untouched, so the golden file and `tests/test_qblock_chain5_golden.py` continue to pass.

**Deliverable 4: scores**

Whole Quantum dimension at this commit: **7.5 / 10**

- Hardware evidence: **4/10** (synthetic counts and sidecars only; no authenticated hardware run or policy profile yet)
- Ledger integration: **8/10** (chain 5 design B, registration-qualified tips that bind beacon identity without changing unregistered tips, horizon at the contract step, golden preserved)
- Adversarial integrity: **9/10** (v6 paired steering with real alternatives through the byte path, zero gain, explicit reject counts, C5-PARENT cross-registration, horizon enforcement)
- Reproducibility: **8/10** (deterministic pulses, golden files, full `pytest -k qblock` green, ruff clean)

Three cheapest steps to the next point:
1. Add a minimal authenticated beacon adapter test (even a stub that rejects unauthenticated pulses) so hardware evidence moves off pure synthetic.
2. Raise the registration mutant count back to ≥30 with the unchanged-copy harness and land it in CI.
3. Make the v6 steering experiment a required CI check (or a short deterministic subset) so the adversarial numbers stay frozen.

**Acceptance**

Commands run:

```
ruff check src tests experiments
mypy src
PYTHONPATH=src python -m pytest tests -k qblock -q --tb=no
```

Real output:

```
All checks passed!
--- mypy ---
src/simtheory/spacetime.py:225: error: Incompatible types in assignment (expression has type "ndarray[tuple[int, ...], dtype[unsignedinteger[_8Bit]]]", variable has type "ndarray[tuple[int], dtype[unsignedinteger[_8Bit]]]")  [assignment]
Found 1 error in 1 file (checked 39 source files)
--- pytest ---
570 passed, 14 skipped, 966 deselected in 156.68s (0:02:36)
```

The mypy error is pre-existing in `spacetime.py` and is not introduced by the files delivered here. All qblock tests (including the new registration identity tests, mutants with the unchanged-copy check, and the v6 structure test) pass.
