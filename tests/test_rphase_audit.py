"""AC. Independent sampling oracle and adversarial publications on a short prefix."""

from dataclasses import replace
from hashlib import sha256
from struct import pack
from typing import Any

import pytest

from simtheory import ledger as L
from simtheory import rphase_audit as A
from simtheory import rphase_ledger as R
from simtheory.contracts.rational_phase_walk import Orbit, RationalPhaseWalk as Walk, Site

T = 5
BEACON = sha256(b"audit tests").digest()


def _history():
    chain = R.Chain.start(Walk.start(1))
    genesis = R.genesis_bytes(chain.world)
    openings = {}
    for h in range(1, T + 1):
        parent = R.snapshot_bytes(chain.world)
        chain.advance()
        openings[h] = A.Opening(parent, A.expand(chain.world))
    return genesis, chain.blocks, openings, chain.world


def _seal(headers, openings):
    tip = headers[-1].hash()
    rows = [A.row(b, openings[b.height].vector) for b in headers[1:]]
    return rows, A.Pin(headers[0].state_root, T, tip, A.commitment(tip, rows))


def _oracle(pin, beacon, m, k):
    # Materialize a dense shrinking pool, independently of sparse swaps.
    def pick(n, count, tag):
        pool = list(range(n))
        selected = []
        for counter in range(1024):
            x = int.from_bytes(sha256(tag + pack("<Q", counter)).digest(), "big")
            if x >= 2**256 - (2**256 % len(pool)):
                continue
            j = x % len(pool)
            selected.append(pool[j])
            pool[j] = pool[-1]
            pool.pop()
            if len(selected) == count:
                return tuple(selected)
        raise AssertionError("draw exhausted")

    material = pin.publication + beacon
    heights = sorted(i + 1 for i in pick(pin.length, m, b"AC-1/H" + material))
    return tuple(A.Sample(h, pick(16, k, b"AC-1/C" + material + pack("<Q", h))) for h in heights)


def test_draw_bounds():
    _, headers, openings, _ = _history()
    _, pin = _seal(headers, openings)
    bad: Any
    for bad in (0, -1, True, 17):
        with pytest.raises(L.InvalidBlock):
            A.draw(pin, BEACON, 1, bad)
    for bad in (0, -1, True, T + 1):
        with pytest.raises(L.InvalidBlock):
            A.draw(pin, BEACON, bad, 1)
    for bad in (bytearray(BEACON), BEACON[:-1], BEACON + b"."):
        with pytest.raises(L.InvalidBlock):
            A.draw(pin, bad, 1, 1)
        with pytest.raises(L.InvalidBlock):
            A.draw(replace(pin, publication=bad), BEACON, 1, 1)
    for bad in (0, True, 1058):
        with pytest.raises(L.InvalidBlock):
            A.draw(replace(pin, length=bad), BEACON, 1, 1)


def test_draw_reference():
    _, headers, openings, _ = _history()
    _, pin = _seal(headers, openings)
    for beacon in (BEACON, bytes(32)):
        for m, k in ((1, 1), (3, 7), (T, 16)):
            plan = A.draw(pin, beacon, m, k)
            assert plan == _oracle(pin, beacon, m, k)
            assert len({r.height for r in plan}) == len(plan) == m
            for r in plan:
                assert 1 <= r.height <= T and len(set(r.sites)) == len(r.sites) == k
                assert all(0 <= i < 16 for i in r.sites)


def test_rejection_sampling(monkeypatch):
    # 2^256-1 is the first forbidden value at pool size 5, legal at size 4.
    class Word:
        def __init__(self, prefix):
            self.counter = int.from_bytes(prefix[-8:], "little")

        def digest(self):
            return (2**256 - 1, 7, 2**256 - 1)[self.counter].to_bytes(32, "big")

    monkeypatch.setattr(A, "sha256", Word)
    assert A._choose(5, 2, b"") == (2, 3)


def test_cell_binding():
    _, headers, openings, end = _history()
    site = end.site(0, 0)
    # These sites agree in value but must have distinct commitments.
    assert site == end.site(1, 1)
    assert A.cell(T, 0, site) != A.cell(T, 5, site)
    assert A.cell(T, 0, site) != A.cell(T - 1, 0, site)
    v = openings[T].vector
    assert A.row(headers[-1], v) != A.row(headers[-2], v)
    rows, pin = _seal(headers, openings)
    assert A.commitment(bytes(32), rows) != pin.publication
    assert A.commitment(pin.tip_hash, rows[::-1]) != pin.publication
    bad: Any
    for bad in (-1, 16, True):
        with pytest.raises(L.InvalidBlock):
            A.cell(T, bad, site)
    for bad in (v[:-1], v + b".", bytearray(v)):
        with pytest.raises(L.InvalidBlock):
            A.row(headers[-1], bad)


def _never_fetch(h):
    pytest.fail(f"requested witness {h} before checking anchors and header path")


def test_anchor_binding():
    g, headers, openings, _ = _history()
    rows, pin = _seal(headers, openings)
    wrong = headers[-2].hash()
    for bad in (replace(pin, tip_hash=wrong, publication=A.commitment(wrong, rows)),
                replace(pin, publication=A.commitment(pin.tip_hash, rows[::-1])),
                replace(pin, length=T - 1), replace(pin, genesis_root=bytes(32))):
        with pytest.raises(L.InvalidBlock):
            A.audit(g, headers, rows, bad, BEACON, 1, 1, _never_fetch)
    for path, manifest in ((headers[:-1], rows), (headers, rows[:-1]), (headers, rows[::-1])):
        with pytest.raises(L.InvalidBlock):
            A.audit(g, path, manifest, pin, BEACON, 1, 1, _never_fetch)


def test_disconnected_path():
    for h in (0, 2):
        g, headers, openings, _ = _history()
        headers[h] = replace(headers[h], parent_hash=bytes(32))
        for j in range(h + 1, T + 1):
            headers[j] = replace(headers[j], parent_hash=headers[j - 1].hash())
        rows, pin = _seal(headers, openings)
        with pytest.raises(L.InvalidBlock):
            A.audit(g, headers, rows, pin, BEACON, 1, 1, _never_fetch)


def test_opening_binding():
    g, headers, openings, _ = _history()
    rows, pin = _seal(headers, openings)
    h = _oracle(pin, BEACON, 1, 1)[0].height
    stale = openings[h % T + 1]
    missing: dict[int, A.Opening] = {}
    with pytest.raises(L.InvalidBlock, match="missing opening"):
        A.audit(g, headers, rows, pin, BEACON, 1, 1, missing.__getitem__)
    for bad in (replace(openings[h], parent=stale.parent), replace(openings[h], vector=stale.vector),
                replace(openings[h], vector=bytes(512)), replace(openings[h], parent=b"")):
        with pytest.raises(L.InvalidBlock) as exc:
            A.audit(g, headers, rows, pin, BEACON, 1, 1, {h: bad}.__getitem__)
        assert not isinstance(exc.value, A.SampleMismatch)


def test_requested_only(monkeypatch):
    g, headers, openings, _ = _history()
    rows, pin = _seal(headers, openings)
    plan = _oracle(pin, BEACON, 2, 3)
    seen, checked = [], []
    digest = A.cell

    def fetch(h):
        seen.append(h)
        # An untrusted provider must not be able to switch already checked inputs.
        rows.clear()
        headers.clear()
        return openings[h]

    def trace(h, i, site):
        checked.append((h, i))
        return digest(h, i, site)

    monkeypatch.setattr(A, "cell", trace)
    assert A.audit(g, headers, rows, pin, BEACON, 2, 3, fetch) == plan
    assert seen == [r.height for r in plan]
    assert checked == [(r.height, i) for r in plan for i in r.sites]


def _negate(site: Site) -> Site:
    e, n, w, s = ((-x, -y) for x, y in site)
    return e, n, w, s


def test_false_cell():
    g, headers, openings, end = _history()
    i = 6
    v = openings[T].vector
    flipped = _negate(end.site(i % 4, i // 4))
    bad = A.cell(T, i, flipped)
    assert bad != v[32 * i:32 * (i + 1)]
    openings[T] = replace(openings[T], vector=v[:32 * i] + bad + v[32 * (i + 1):])
    rows, pin = _seal(headers, openings)
    outcomes = set()
    for j in range(16):
        beacon = j.to_bytes(32, "big")
        plan = _oracle(pin, beacon, T, 4)
        hit = i in plan[-1].sites
        outcomes.add(hit)
        if hit:
            with pytest.raises(A.SampleMismatch) as exc:
                A.audit(g, headers, rows, pin, beacon, T, 4, openings.__getitem__)
            assert (exc.value.height, exc.value.site) == (T, i)
        else:
            assert A.audit(g, headers, rows, pin, beacon, T, 4, openings.__getitem__) == plan
    assert outcomes == {True, False}
    with pytest.raises(A.SampleMismatch):
        A.audit(g, headers, rows, pin, BEACON, T, 16, openings.__getitem__)


def test_false_orbit():
    g, headers, openings, end = _history()
    fake = replace(end, orbit=Orbit(_negate(end.orbit.psi)))
    headers[-1] = replace(headers[-1], state_root=fake.state_root())
    R.validate_checkpoint(fake, headers[-1])
    openings[T] = replace(openings[T], vector=A.expand(fake))
    rows, pin = _seal(headers, openings)
    with pytest.raises(R.ReplayMismatch):
        A.audit(g, headers, rows, pin, BEACON, T, 1, openings.__getitem__)


def test_cells_match_published_rows():
    """Grok SW P1: pin the absolute cell record layout against the frozen AC packet.

    rows.hex is SHA-pinned in test_rphase_publication and was cross-checked there against an
    independent two-channel oracle, so a change to the cell index byte, height field or
    payload order in production now fails here.
    """
    from pathlib import Path

    rows = bytes.fromhex(
        (Path(__file__).resolve().parents[1] / "runs/2026-12-26_rphase_ledger/rows.hex").read_text(encoding="ascii")
    )
    chain = R.Chain.start(Walk.start(1))
    for h in range(1, 4):
        chain.advance()
        assert A.row(chain.blocks[-1], A.expand(chain.world)) == rows[32 * (h - 1): 32 * h], h
    one = A.cell(7, 5, ((1, 2), (3, 4), (5, 6), (7, 8)))
    payload = b"".join(A.encode(v) for v in range(1, 9))
    assert one == L.H(b"st-rp-cell", pack("<QB", 7, 5) + payload)
