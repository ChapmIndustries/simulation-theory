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


def test_horizon_must_fit_entirely() -> None:
    """Automated review of PR 73: the first pulse fits but the tenth does not, so the experiment cannot finish."""
    r = make_reg(start=2**64 - 3, stride=2, horizon=10, anchor_index=0)
    assert r.first_selecting_pulse() <= 2**64 - 1
    with pytest.raises(regmod.Reject) as ei:
        regmod.check_registration(r, lookup_ok, 0)
    assert ei.value.code == regmod.R_RANGE
    # the largest horizon that does fit is accepted
    regmod.check_registration(make_reg(start=2**64 - 21, stride=2, horizon=10, anchor_index=0), lookup_ok, 0)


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
