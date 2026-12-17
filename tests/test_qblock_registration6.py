"""Synthetic authorities and a separate historical NIST replay."""

from dataclasses import FrozenInstanceError, replace
from hashlib import blake2b

import pytest

from experiments import qblock_registered_nist_demo as demo
from simtheory.ledger import H
from simtheory.quantum import qblock as q
from simtheory.quantum import qblock_chain5 as c
from simtheory.quantum import qblock_registration6 as r
from simtheory.quantum.qblock_beacon import BeaconDescriptor

D = BeaconDescriptor(2, 0, 99, b"d" * 64, 2**2047 + 1).to_bytes()
E = b"e" * 32


def pulse(i):
    return blake2b(i.to_bytes(8, "little"), person=b"fake-nist").digest()


def fixture(mod=r, lookup=pulse, manifest=None, bounds=(1, 2, 2, 3, 4, 5), desc=D, **kw):
    g, m = demo.setup()
    if manifest is not None:
        m = manifest
        g = replace(g, manifest_digest=m.digest())
    p = mod.ExperimentPolicy(kw.get("experiment_id", E), kw.get("horizon", 2))
    reg = replace(
        mod.Registration(E, H(b"st-qb-c6-beacon", desc), g.hash(), 1000, 1, 2, 999, pulse(999), p.digest()), **kw
    )
    event = mod.PublicationEvidence(b"L" * 32, bounds).to_bytes(reg)
    return mod.MemoryRegistry(D, lookup, [event]), [
        reg.to_bytes(),
        g.to_bytes(),
        m.to_bytes(),
        desc,
        p.to_bytes(),
        event,
    ]


def fail(s, reason=0):
    h = s.chain.quantum_height + 1
    i = s.chain.sel(h)
    return c.FailRec(
        s.chain.chain_tip, h, i, pulse(i), reason, c.forced_successor5(pulse(i), s.chain.basis, h)
    ).to_bytes()


def outcome(fn):
    try:
        fn()
    except c.Reject as exc:
        return exc.code
    return "accepted"


def test_nist():
    data = demo.build()
    assert len(data["records"]) == 6
    for i, expected in enumerate(data["states"]):
        s = demo.replay(dict(data, records=data["records"][:i]))
        assert s.status == "retrospective" and demo.snapshot(s) == expected
        assert s.denominator == (i, 0, 6 - i)
    assert s.identity[1].hex() == "6c1e4dd9ad5069da9fded74a6c4da28f2283fad73d864934ecf0843c903beddc"


def test_identity():
    book, a = fixture()
    s = book.open(*a)
    assert len(a[0]) == 232 and s.identity[0] == H(b"st-qb-c6-reg", a[0])
    assert book.open(*a).identity == s.identity
    with pytest.raises(FrozenInstanceError):
        s.registration = replace(s.registration, horizon=5)
    with pytest.raises(TypeError):
        replace(s, registration=replace(s.registration, horizon=5))
    with pytest.raises(TypeError):
        r.RegisteredChain6()
    _, b = fixture(horizon=3)
    assert outcome(lambda: book.open(*b)) == "C6-REG-DUPLICATE"
    other, b = fixture(experiment_id=b"X" * 32)
    t = other.open(*b)
    assert s.identity != t.identity and s.identity[1] == t.identity[1]
    assert t.append_fail().identity != s.append_fail().identity
    for value in (999, b"", r.RETRO, b[5]):
        assert outcome(lambda value=value: book.open(*a[:5], value)) == r.PUB
    with pytest.raises(c.Reject, match="provisional only"):
        book.open(*a[:5])


def test_order():
    calls = []
    book, a = fixture(lookup=lambda i: calls.append(i), genesis_hash=bytes(32), stride=0, anchor_value=bytes(64))
    assert outcome(lambda book=book, a=a: book.open(*a)) == "C6-REG-GENESIS"
    for k in (1, 2):
        args = a.copy()
        args[k] = b""
        assert outcome(lambda args=args: book.open(*args)) == c.R_GENESIS
    assert not calls
    book, a = fixture(start_pulse=c.U64_MAX - 2)
    assert book.open(*a).append_fail().append_fail().denominator == (0, 2, 0)
    for n in (c.U64_MAX - 1, c.U64_MAX):
        book, a = fixture(start_pulse=n, lookup=lambda i: calls.append(i))
        assert outcome(lambda book=book, a=a: book.open(*a)) == "C6-REG-SCHEDULE"
    assert not calls
    reg = r.Registration.from_bytes(a[0])
    for kw in (dict(stride=True), dict(anchor_value=bytearray(64)), dict(horizon=-1), dict(start_pulse=2**64)):
        assert outcome(lambda kw=kw: replace(reg, **kw).to_bytes()) == r.FORMAT
    for bad in (a[0][:-1], a[0] + b"x", bytearray(a[0]), b"QRG5" + a[0][4:], a[0][:4] + bytes(4) + a[0][8:]):
        assert outcome(lambda bad=bad: r.Registration.from_bytes(bad)) == r.FORMAT


@pytest.mark.parametrize(
    "error,code",
    [
        (IndexError, c.R_BEACON_ERROR),
        (c.BeaconAuthError, r.ANCHOR),
        (c.PulseMissing, r.ANCHOR),
        (c.BeaconConflict, c.R_BEACON_CONFLICT),
    ],
)
def test_anchor(error, code):
    def broken(i):
        raise error()

    book, a = fixture(lookup=broken)
    assert outcome(lambda book=book, a=a: book.open(*a)) == code


@pytest.mark.parametrize("wire", [True, False])
def test_conflict(wire):
    calls = []

    def lookup(i):
        calls.append(i)
        if len(calls) == 2:
            raise c.BeaconConflict()
        return pulse(i)

    book, a = fixture(lookup=lookup)
    s = book.open(*a)
    for fn in (
        lambda: s.append(fail(s)) if wire else s.append_fail(),
        s.append_fail,
        lambda book=book, a=a: book.open(*a),
    ):
        assert outcome(fn) == c.R_BEACON_CONFLICT
    assert calls == [999, 1001] and s.denominator == (0, 0, 2)


def test_horizon():
    calls = []
    book, a = fixture(lookup=lambda i: calls.append(i) or pulse(i), horizon=1)
    s = book.open(*a)
    assert outcome(lambda: s.append_reveal(b"", None)) == c.R_FORMAT
    assert outcome(lambda: s.append_fail(True)) == c.R_REASON
    assert calls == [999]
    t = s.append_fail()
    assert outcome(lambda: t.append(b"")) == c.R_FORMAT
    assert outcome(lambda: t.append(fail(s))) == c.R_HEIGHT
    assert outcome(lambda: t.append(fail(t))) == "C6-HORIZON"
    assert outcome(lambda: t.append_reveal(bytes(543), None)) == "C6-HORIZON"
    assert outcome(t.append_fail) == "C6-HORIZON"
    assert calls == [999, 1001]
    assert outcome(lambda: c.forced_successor5(bytes(64), 5, 2**64)) == c.R_HEIGHT


def test_manifest_and_attempts():
    _, m = demo.setup()
    entries = list(m.circuits)
    book, a = fixture(manifest=q.Manifest(entries))
    s = book.open(*a)
    entries.clear()
    assert s.chain.manifest == m
    for bad in (
        q.Manifest(()),
        q.Manifest(m.circuits[:-1]),
        q.Manifest(m.circuits, 1),
        q.Manifest(m.circuits + ((99, 5, bytes(32)),)),
    ):
        b, args = fixture(manifest=bad)
        assert outcome(lambda b=b, args=args: b.open(*args)) == r.POLICY
    row = demo.reveal(s, pulse(1001))
    rec = c.RevealRec.from_bytes(row[0]).record
    side = q.Sidecars(*row[1:])
    for bad in ("text", bytearray(side.logical)):
        assert outcome(lambda bad=bad: s.append_reveal(rec, replace(side, logical=bad))) == c.R_SIDECAR
    assert outcome(lambda: s.append_reveal(rec, replace(side, logical=b"changed"))) == c.R_QUANTUM
    assert outcome(lambda: s.append_fail(7)) == c.R_REASON
    assert outcome(lambda: s.append(fail(s, 7))) == c.R_REASON
    assert outcome(lambda: s.append(fail(s, 7), side)) == c.R_SIDECAR
    for kw in (dict(job_id="retry"), dict(backend_name="device")):
        badrec = replace(q.Record.from_bytes(rec), **kw).to_bytes()
        assert outcome(lambda badrec=badrec: s.append_reveal(badrec, side)) == "C6-ATTEMPT"
    t = s.append_reveal(rec, side)
    assert outcome(s.append_fail) == "C6-ATTEMPT"
    assert t.denominator == (1, 0, 1)
    assert r.replay_registered(book, *a, [row, (fail(t),)]).denominator == (1, 1, 0)


def test_zero_support():
    book, a = fixture(lookup=lambda i: pulse(1028) if i == 1001 else pulse(i))
    s = book.open(*a)
    counts = (0, 0, 0, 722, 0, 718, 969, 0, 0, 969, 718, 0, 0, 0, 0, 0)
    row = demo.reveal(s, pulse(1028), counts)
    side = q.Sidecars(*row[1:])
    assert s.chain.append(row[0], side).basis == 12
    assert outcome(lambda: s.append(row[0], side)) == "C6-ATTEMPT"


def test_steering():
    book, a = fixture()
    s = book.open(*a)
    for start in range(1001, 1017):
        _, args = fixture(start_pulse=start)
        assert outcome(lambda args=args: book.open(*args)) == "C6-REG-DUPLICATE"
    row = demo.reveal(s, pulse(1001))
    t = s.append(row[0], q.Sidecars(*row[1:]))
    fresh, args = fixture()
    u = fresh.open(*args).append_fail()
    assert t.chain.basis == u.chain.basis
    assert t.append_fail().chain.basis == u.append_fail().chain.basis
    assert outcome(lambda: t.append(fail(s))) == c.R_HEIGHT
    assert outcome(lambda: s.append(fail(s))) == "C6-ATTEMPT"
    assert u.denominator == (0, 1, 1)


def test_complete_log():
    calls = []
    book, a = fixture(lookup=lambda i: calls.append(i) or pulse(i), horizon=3)
    s = book.open(*a)
    row = demo.reveal(s, pulse(1001))
    rec = c.RevealRec.from_bytes(row[0]).record
    t = s.append_reveal(rec, q.Sidecars(*row[1:])).append_fail()
    assert calls == [999, 1001, 1002]
    assert [t.attempt(i) for i in range(1, 4)] == ["FIRST_PASS", "OMITTED", "NOT_ADMITTED"]
    assert t.denominator == (1, 1, 1)
    assert book.census() == {E: s.identity[0]}
    assert t.chain.chain_tip == H(c.P_FAIL5, fail(s.append(row[0], q.Sidecars(*row[1:]))))
    assert calls == [999, 1001, 1002, 1001]


def test_publication_and_precedence():
    for bounds in ((1, 3, 2, 4, 5, 6), (1, 2, 2, 5, 4, 6), (1, 2, 2, 4, 4, 4), (1, 2, 6, 7, 4, 5)):
        book, a = fixture(bounds=bounds)
        assert outcome(lambda book=book, a=a: book.open(*a)) == "C6-REG-PROSPECTIVE"
    book, a = fixture()
    assert outcome(lambda: book.open(a[0], a[1], a[2], D + b"x", b"x")) == r.BEACON
    assert outcome(lambda: book.open(*a[:4], b"x")) == r.POLICY
    assert outcome(lambda: book.open(*a[:5], a[5][:-1] + b"x")) == r.PUB
    s = book.open(*a)
    bad = replace(c.FailRec.from_bytes(fail(s, 7)), successor_basis=99)
    assert outcome(lambda: s.append(bad.to_bytes())) == c.R_REASON
    assert outcome(lambda: s.append(replace(bad, select_index=999).to_bytes())) == c.R_SELECT
    assert outcome(lambda: s.append(a[0])) == c.R_KIND
    assert s.denominator == (0, 0, 2)


def test_anchor_latch_and_lookup_error():
    calls = []

    def lookup(i):
        calls.append(i)
        if len(calls) == 1:
            raise c.BeaconConflict()
        return pulse(i)

    book, a = fixture(lookup=lookup)
    for _ in range(2):
        assert outcome(lambda: book.open(*a)) == c.R_BEACON_CONFLICT
    assert calls == [999]

    def broken(i):
        if i != 999:
            raise IndexError()
        return pulse(i)

    book, a = fixture(lookup=broken)
    assert outcome(book.open(*a).append_fail) == c.R_BEACON_ERROR
