"""AB witnesses. Keep full replays in the CLI and bounded cases in pytest."""

from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
from pathlib import Path
from typing import Any

import pytest

from experiments import rational_phase_walk_differential as ab
from impl import rational_phase_walk_ref as ref
from simtheory.contracts import rational_phase_walk as prod

Q = 1 << 30


def test_schedule_is_frozen_and_legal() -> None:
    fixed, sample = ab.schedules()
    assert [len(fixed), len(sample)] == [27, 270]
    assert fixed == [(s, q, p, m, 1024) for q, p in ref.PULSES for s in (1, 2, 3) for m in range(3)]
    assert len(set(sample + fixed)) == 297
    assert all(1 <= T <= prod.tick_cap(q) for _, q, _, _, T in sample)
    assert sum(case[4] for case in sample) == 37135
    assert sum(max(0, case[4] - 1024) for case in sample) == 279
    for i, row in enumerate(fixed):
        group = sample[10 * i : 10 * (i + 1)]
        assert all(case[:4] == row[:4] for case in group)
        assert [case[-1] for case in group] == sorted(case[-1] for case in group)
    assert (fixed, sample) == ab.schedules()


@pytest.mark.parametrize("path", list(ab.PINS))
def test_pin_rejects_one_byte(tmp_path: Path, path: str) -> None:
    for source in ab.PINS:
        dest = tmp_path / source
        dest.parent.mkdir(parents=True, exist_ok=True)
        data = (ab.ROOT / source).read_bytes()
        dest.write_bytes(data if source != path else data + b" ")
    with pytest.raises(ab.Difference, match="source pin") as err:
        ab.verify_sources(tmp_path)
    assert path in str(err.value)


@pytest.mark.parametrize("case", ab.schedules()[0])
def test_every_setting_and_seeded_prefix(case: ab.Case) -> None:
    # The first seeded job in each stratum group ends within eight ticks.
    fixed, sampled = ab.schedules()
    short = sampled[10 * fixed.index(case)]
    prefix = ab.replay(short)
    row = ab.replay((*case[:4], 12))
    assert len(row.production) == 13 * 32
    assert row.production == row.reference
    assert row.production.startswith(prefix.reference)
    assert row.last_bits == 1 + 12 * (64 if case[1] == 2 * Q else 62)


def test_rounding_and_angle_edges() -> None:
    for div in (ref.nearest_even, prod.nearest_even):
        assert [div(n, 2) for n in range(-7, 8, 2)] == [-4, -2, -2, 0, 0, 2, 2, 4]
        with pytest.raises(ValueError):
            div(0, 0)
        with pytest.raises(TypeError):
            div(True, 2)
        for q in (Q, 2 * Q):
            for sign in (-1, 1):
                end = sign * (q // 256)
                assert div(2 * end + sign, 2) == end
                assert div(4 * end + 3 * sign, 4) == end + sign
                assert ref.rotation(q, end) == prod.link(q, end)
                for link in (ref.rotation, prod.link):
                    with pytest.raises(ValueError):
                        link(q, end + sign)
    assert ref.rotation(Q, 0) == (4 * Q**2, 0, 4 * Q**2)


def test_vectors_and_second_velocity() -> None:
    start = ref.Slice.start(3, Q, 17)
    assert start.root().hex() == "df42fc81645b9648019a8cda9939577a61b6896c5f69cb8612d8b6c8fa009a85"
    one = start.step()
    assert one.a == -3217
    b, c, D = 4 * Q**2 - 3217**2, -4 * Q * 3217, 4 * Q**2 + 3217**2
    assert one.state.origin == ((c - b, -b - c), (c - b, b + c), (b + c, b - c), (b + c, c - b))
    assert (one.state.L, one.state.U, one.state.V) == (D, 2 * D**2, -710 * D**2)
    assert one.currents == ((0, 0),) * 16
    two = one.state.step().state
    assert two.j[0] * D**2 == -b * c * two.rho > 0
    assert two.I == -two.j[0]
    assert two.W > 0
    assert start.t == 0 and one.state.t == 1


def test_wire_examples() -> None:
    for encode in (prod.encode, ref.encode):
        assert encode(0) == bytes(5)
        assert encode(-256) == bytes.fromhex("01020000000001")
        assert encode(255) == bytes.fromhex("0001000000ff")
        with pytest.raises(TypeError):
            encode(False)


def test_seam_and_incidence_outside_uniform_fixture() -> None:
    # Isolated operator check, never injected as a contract state. Uniform
    # edge data could hide indexing errors in divergence or seam routing.
    empty = ((0, 0),) * 4
    marker = ((1, 0), (0, 0), (2, 0), (0, 0))
    grid = ref.scatter((empty,) * 15 + (marker,), 3, 4)
    live = {(u, k): z for u, cell in enumerate(grid) for k, z in enumerate(cell) if z != (0, 0)}
    assert live == {(12, 0): (3, 4), (3, 1): (3, -4), (14, 2): (6, -8), (11, 3): (6, 8)}
    edges = ref.crossings(ref.magnitudes(grid), 1)
    assert {u: v for u, v in enumerate(edges) if v != (0, 0)} == {11: (0, -100), 14: (-100, 0), 15: (25, 25)}
    div = [ref.divergence(edges, u) for u in range(16)]
    assert {u: v for u, v in enumerate(div) if v} == {3: -25, 11: -100, 12: -25, 14: -100, 15: 250}
    assert sum(div) == 0


@pytest.mark.parametrize("q,cap", [(Q, 1057), (2 * Q, 1024)])
def test_valid_last_slice_rejects_next(q: int, cap: int) -> None:
    # Direct phase-off endpoint fixture. Eight steps reproduce injection
    # times 16 after removing L. Both caps are 0 or 1 modulo eight.
    L = 1 << ((62 if q == Q else 64) * cap)
    H = (L * L) << cap
    pattern = ref.INJECTION if cap % 8 == 0 else ((-1, -1), (-1, 1), (1, 1), (1, -1))
    scale = L << (cap // 2)
    e, n, w0, s = ((x * scale, y * scale) for x, y in pattern)
    wave = (e, n, w0, s)
    params = (1, q, 17, 2, cap, L, H, 0, 0, 0)
    r = ref.Slice(*params, wave)
    w = prod.RationalPhaseWalk(*params, prod.Orbit(wave))
    assert r.root() == w.state_root()
    assert prod.tick_cap(q) == cap
    assert L.bit_length() <= 65544 < L.bit_length() + r.increment
    for state in (r, w):
        with pytest.raises(ValueError):
            state.step()


def test_reject_invalid_slices_and_failed_kick_is_atomic() -> None:
    start = ref.Slice.start(1, Q, 17)
    with pytest.raises(FrozenInstanceError):
        start.t = 1  # type: ignore[misc]  # probe the frozen boundary
    with pytest.raises(TypeError):
        replace(start, s=True)
    with pytest.raises(ValueError, match="channels"):
        wrong_shape: Any = list(start.origin)
        replace(start, origin=wrong_shape)
    with pytest.raises(ValueError, match="component"):
        replace(start, origin=((1 << 66076, 0), *start.origin[1:]))
    with pytest.raises(ValueError, match="injection"):
        replace(start, V=1)
    one = start.step().state
    for key in ("U", "W", "I", "L"):
        with pytest.raises(ValueError):
            change: dict[str, Any] = {key: 0 if key == "L" else getattr(one, key) + 1}
            replace(one, **change)
    # Exact negative half-bin at a legal outer bin. The next kick exceeds
    # the range. This is an imported local fixture, not a replay sample.
    # Use a zero-bin denominator so that both half-bin endpoints are representable.
    fixture = replace(ref.Slice.start(1, Q, 17, 2).step().state, mode=0)
    outer = (Q // 256 * 2 + 1) * 904 * fixture.B
    assert outer % (2 * Q) == 0
    edge = replace(fixture, V=-(outer // (2 * Q)))
    saved = edge.root()
    with pytest.raises(ValueError, match="bin"):
        edge.step()
    assert edge.root() == saved
    with pytest.raises(ValueError, match="angle"):
        replace(edge, V=edge.V - 1)
    other = replace(prod.RationalPhaseWalk.start(1, Q, 17, 2).step(), mode=0, V=edge.V)
    assert other.state_root() == saved
    with pytest.raises(ValueError, match="link outside"):
        other.step()
    assert other.state_root() == saved
    with pytest.raises(ValueError, match="angle"):
        replace(other, V=other.V - 1)


def test_controls_preserve_probe_and_zero_phase() -> None:
    on, probe, silent = (ref.Slice.start(2, Q, 17, m) for m in range(3))
    for _ in range(2):
        on, probe, silent = on.step().state, probe.step().state, silent.step().state
    assert probe.j == on.j and probe.j[0] > 0
    assert probe.I == -probe.j[0] and probe.W == 0 and probe.U << 17 == probe.B
    assert probe.V == -710 * probe.U
    assert silent.j == (0, 0) and silent.L == (4 * Q * Q) ** 2 and silent.V == silent.W == silent.I == 0


def test_import_policies_are_distinct_from_replay() -> None:
    # These local screens intentionally differ. Revisit if production's
    # imported-control contract is strengthened in a future pinned version.
    w = prod.RationalPhaseWalk.start(1, Q, 17, 1).step()
    r = ref.Slice.start(1, Q, 17, 1).step().state
    assert replace(w, V=0).state_root() != w.state_root()
    with pytest.raises(ValueError, match="feedback-off link"):
        replace(r, V=0)
    w = prod.RationalPhaseWalk.start(1, Q, 17, 0).step()
    r = ref.Slice.start(1, Q, 17, 0).step().state
    assert replace(w, mode=2, V=0).L != 4 * Q**2
    with pytest.raises(ValueError, match="phase-off"):
        replace(r, mode=2, V=0)


def test_loose_envelope_is_only_a_local_screen() -> None:
    L = 4 * Q**2 + (Q // 256) ** 2 + 1
    wave = ((-L, -L), (-L, L), (L, L), (L, -L))
    args = (1, Q, 17, 0, 1, L, 2 * L * L, 0, 0, 0)
    r = ref.Slice(*args, wave)
    w = prod.RationalPhaseWalk(*args, prod.Orbit(wave))
    assert r.root() == w.state_root()
    assert L > prod.link(Q, Q // 256)[2]
    assert r.root() != ref.Slice.start(1, Q, 17).step().state.root()


@pytest.mark.parametrize("key", ["L", "B", "U", "V", "W", "I", "rho", "beta", "j"])
def test_corrupt_one_numerator(key: str) -> None:
    w = prod.RationalPhaseWalk.start(1)
    r = ref.Slice.start(1, Q, 17)
    value = (1, -1) if key == "j" else getattr(r, key) + 1
    object.__setattr__(r, key, value)  # bypass constructor in this isolated negative test only
    with pytest.raises(ab.Difference, match={"beta": "background", "j": "current"}.get(key, key)):
        ab.check_slice(w, r)


@pytest.mark.parametrize("k", range(8))
def test_every_channel_component(k: int) -> None:
    w = prod.RationalPhaseWalk.start(1)
    r = ref.Slice.start(1, Q, 17)
    cells = [list(z) for z in r.origin]
    cells[k // 2][k % 2] += 1
    object.__setattr__(r, "origin", tuple(tuple(z) for z in cells))
    with pytest.raises(ab.Difference, match="ENWS"[k // 2] + r"\." + ("real", "imag")[k % 2]):
        ab.check_slice(w, r)


@pytest.mark.parametrize(
    "key,why",
    [
        ("gauss", "Gauss"),
        ("continuity", "continuity"),
        ("currents", "oriented fluxes"),
        ("fields", "electric fields"),
        ("grid", "site"),
        ("a", "^a "),
        ("D", "^D "),
    ],
)
def test_fault_in_single_hop(key: str, why: str) -> None:
    old = prod.RationalPhaseWalk.start(1)
    r = ref.Slice.start(1, Q, 17).step()
    value = getattr(r, key)
    if key == "grid":
        value = (*value[:15], ref.INJECTION)
    elif key in ("fields", "currents"):
        value = (*value[:15], (1, 1))
    elif key in ("gauss", "continuity"):
        value = (*value[:15], 1)
    else:
        value += 1
    with pytest.raises(ab.Difference, match=why):
        ab.check_slice(old.step(), r.state, old, replace(r, **{key: value}))


def test_root_only_mutant_names_case_and_tick(monkeypatch: pytest.MonkeyPatch) -> None:
    root = ref.Slice.root

    def mutant(state: ref.Slice) -> bytes:
        raw = root(state)
        return bytes([raw[0] ^ 1]) + raw[1:] if state.t == 3 else raw

    monkeypatch.setattr(ref.Slice, "root", mutant)
    with pytest.raises(ab.Difference, match=r"case=.* t=3 .*st-rphase-v01"):
        ab.replay((2, Q, 17, 1, 6))


def test_missing_row_and_corrupt_stream_fail() -> None:
    case = (1, Q, 17, 0, 2)
    row = ab.replay(case)
    assert sha256(row.production).digest() == sha256(row.reference).digest()
    with pytest.raises(ValueError):
        ab.summarize("XB-3", [case], [])
    with pytest.raises(ab.Difference, match="counts"):
        ab.summarize("XB-3", [case], [row])
    with pytest.raises(ab.Difference, match="reference length"):
        ab.summarize("XB-3", [case], [replace(row, reference=row.reference[:-1])])
    with pytest.raises(ab.Difference, match="row roots"):
        ab.summarize("XB-3", [case], [replace(row, reference=row.reference[::-1])])
