"""RM-37. Run with PYTHONPATH=src python experiments/rm37_chem_em.py."""

from __future__ import annotations

import json
import math
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from simtheory.contracts import chemistry_em as ce
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.lattice_em import EMState

REG = "e332faaf023ba69cf4bf5537e41f9ed98526498cd239483c6ba6b5683c2117a7"
N, TICKS = 4, 4096
A, R = ce.A, ce.R


def _xy(axis: int, u: int, v: int) -> b.Vector:
    return (u, v, 0) if axis == 0 else (v, u, 0)


def _check(ok: bool, tick: int) -> None:
    if not ok:
        raise ValueError(f"RM-37 invariant at {tick}")


def cloud(axis: int, negative: int) -> ce.State:
    em = EMState.vacuum(N, N)
    points: list[b.Vector] = []
    for j in range(N):
        for i in range(N):
            k, t, _ = _xy(axis, i, j)
            sign = (1, 1, -1, -1)[k]
            (em.ex, em.ey)[axis][j][i] = sign * R // 8
            for q in (1, -1):
                points.append(_xy(axis, k * A + A // 2 - q * sign * A // 16,
                                  t * A + (2 - q) * A // 4))
    p = (b.ZERO,) * len(points)
    frame = b.State(N * A, (b.H, negative) * (N * N), tuple(points), p)
    labels = (1, -1) * (N * N)
    em.pos, em.neg = ce.deposit(frame, labels)
    return ce.CHEMISTRY_EM.State(frame, labels, em, Fraction(49, 8 * 10**5))


def _cells(s: ce.State) -> tuple[tuple[int, int], ...]:
    return tuple((x // A, y // A) for x, y, _ in s.frame.x)


def _independent(s: ce.State, field: EMState, axis: int) -> None:
    """Rebuild token counts via distances to corners, and energy from raw samples."""
    frame = s.frame
    tick = frame.tick
    counts = [[[0] * N for _ in range(N)] for _ in range(2)]
    for (x, y, _), q in zip(frame.x, s.labels, strict=True):
        x -= x % 256
        y -= y % 256
        for i in (x // A, x // A + 1):
            for j in (y // A, y // A + 1):
                num = R * (A - abs(i * A - x)) * (A - abs(j * A - y))
                counts[int(q < 0)][j % N][i % N] += num // (A * A)
    _check(counts == [field.pos, field.neg] and field.token_totals() == (16 * R, 16 * R), tick)
    _check(not any(map(any, field.gauss_residuals())) and not any(map(any, field.bz))
           and not any(map(any, (field.ey, field.ex)[axis])), tick)
    longitudinal = (field.ex, field.ey)[axis]
    ef = Fraction(49 * sum(x*x for row in longitudinal for x in row), 2 * R**2)
    kin, raw = Fraction(), Fraction()
    for sp, pos, p, q in zip(frame.species, frame.x, frame.p, s.labels, strict=True):
        i, j = pos[0] // A, pos[1] // A
        value = longitudinal[j][i]
        step = round(Fraction(7 * (1 << 28) * value * q, R))
        den = 4 * b.MASS[sp] * b.U
        kin += Fraction(p[axis] * (p[axis] + step), den)
        raw += Fraction(p[axis]**2, den)
        _check(p[1-axis] == 0, tick)
    _check(s.energy.total == ef + kin and s.energy.instantaneous == ef + raw
           and s.energy.kinetic == kin and s.energy.field == ef, tick)


def measure(axis: int, negative: int) -> dict[str, object]:
    first = s = cloud(axis, negative)
    field0, cells = first.em, _cells(first)
    h0 = first.energy.field
    _check(h0 == first.energy.total == first.energy.instantaneous == Fraction(49, 8), 0)
    raw_max, max_error, peak = Fraction(), Fraction(), Fraction()
    changed = flowing = False
    crosses: list[Fraction] = []
    previous = 0
    history = sha256()
    for tick in range(TICKS + 1):
        field = s.em
        _check(field.tick == tick and s.labels == first.labels and s.frame.species == first.frame.species
               and _cells(s) == cells and s.frame.momentum() == b.ZERO and s.support == (0, 0)
               and s.energy.potential == s.energy.bath == 0, tick)
        _independent(s, field, axis)
        history.update(bytes.fromhex(s.root()))
        changed |= field.divergence(0, 0) != field0.divergence(0, 0)
        link = (field.ex, field.ey)[axis][0][0]
        if previous > 0 >= link:
            crosses.append(tick - 1 + Fraction(previous, previous - link))
        previous = link
        max_error = max(max_error, abs(s.energy.total - h0))
        raw_max = max(raw_max, abs(s.energy.instantaneous - h0))
        peak = max(peak, s.energy.kinetic)
        if tick < TICKS:
            s, work = s.step()
            flowing |= work.delivered != 0

    omega = math.sqrt((1 / 1032 + 1 / (1032 if negative == b.H else 16383)) / 16)
    expected = 2 * math.pi / omega
    period = (crosses[-1] - crosses[0]) / (len(crosses) - 1) if len(crosses) >= 2 else Fraction()
    relative = float(period) / expected - 1
    ok = (len(crosses) >= 5 and abs(relative) <= 0.001 and changed and flowing
          and peak * 100 >= 99 * h0 and max_error * 10**5 <= h0 and raw_max * 100 <= h0)
    return dict(axis="xy"[axis], negative="HO"[negative], blocks=TICKS, boundaries=TICKS + 1,
                T0=expected, period=float(period), relative_period_error=relative,
                crossings=[float(t) for t in crosses], peak_transfer=float(peak / h0),
                shadow_drift=float(max_error / h0), raw_drift=float(raw_max / h0),
                changed_rho=changed, current_work=flowing, initial=first.root(), final=s.root(),
                roots_sha256=history.hexdigest(), verdict="PASS" if ok else "FAIL")


def _localized(separation: int, charged: bool) -> ce.State:
    em = EMState.vacuum(N, N)
    x = ((A//2, A//2, 0), (3*A//2, A//2, 0), (3*A//2 + separation, A//2, 0))
    frame = b.State(N * A, (b.H, b.O, b.H), x, (b.ZERO,) * 3)
    labels = (1, -1, 0) if charged else (0, 0, 0)
    em.pos, em.neg = ce.deposit(frame, labels)
    if charged:
        for row in em.ex[:2]:
            row[0] = row[1] = R // 4
    return ce.State(frame, labels, em, Fraction(1, 10))


def approach(charged: bool) -> dict[str, object]:
    """Exploratory after the scored run. Already in the attractive tail at rest."""
    first = s = _localized(3*b.Q//2, charged)
    _check(not s.chemical.bonds, 0)
    events: list[int] = []
    occupied = 0
    drift = Fraction()
    for tick in range(1, 257):
        was = (1, 2) in s.chemical.bonds
        s, _ = s.step()
        now = (1, 2) in s.chemical.bonds
        if now != was:
            events.append(tick)
        occupied += int(now)
        drift = max(drift, abs(s.energy.total - first.energy.total))
    return dict(charged=charged, initial=first.root(), final=s.root(), occupied=occupied,
                switches=events, max_drift_eV=float(drift), initial_V_eV=float(first.energy.potential))


def bonded() -> dict[str, object]:
    """Unscored localized field on an O-H bond and separated positive H."""
    first = s = _localized(99*b.Q//100, True)
    raw_at = 0
    field_offset = kinetic_offset = Fraction()
    peak_b = 0
    drift = raw = mismatch = rounding = chemistry = delivered = Fraction()
    low = high = s.energy.potential
    for _ in range(256):
        s, work = s.step()
        _check((1, 2) in s.chemical.bonds, s.frame.tick)
        drift = max(drift, abs(s.energy.total - first.energy.total))
        if abs(s.energy.instantaneous - first.energy.instantaneous) > raw:
            raw_at = s.frame.tick
            raw = abs(s.energy.instantaneous - first.energy.instantaneous)
            field_offset = Fraction(49 * s.em.energy2(), 2 * R**2) - s.energy.field
            kinetic_offset = s.energy.instantaneous - s.energy.total - field_offset
        mismatch += work.mismatch
        rounding += work.rounding
        chemistry += work.chemical
        delivered += work.delivered
        low, high = min(low, s.energy.potential), max(high, s.energy.potential)
        peak_b = max(peak_b, max(abs(v) for row in s.em.bz for v in row))
    defect = chemistry + s.energy.potential - first.energy.potential
    _check(s.energy.total - first.energy.total == defect + rounding + mismatch, s.frame.tick)
    return dict(blocks=256, initial=first.root(), final=s.root(), peak_b_over_R=peak_b/R,
                potential_min_max_eV=[float(low), float(high)], max_drift_eV=float(drift),
                max_raw_drift_eV=float(raw), chem_defect_eV=float(defect), field_work_eV=float(delivered),
                raw_at=raw_at, field_offset_eV=float(field_offset), kinetic_offset_eV=float(kinetic_offset),
                mismatch_eV=float(mismatch), rounding_eV=float(rounding),
                final_drift_eV=float(s.energy.total - first.energy.total), support_scaled=s.support)


def main() -> None:
    path = Path(__file__).resolve().parents[1] / "runs/2026-12-31_rm37_chem_em_REGISTRATION.md"
    if sha256(path.read_bytes()).hexdigest() != REG:
        raise ValueError("registration hash")
    print("registration", REG, flush=True)
    results: list[str] = []
    for axis, negative in enumerate((b.H, b.O)):
        result = measure(axis, negative)
        print(json.dumps(result, sort_keys=True), flush=True)
        results.append(str(result["verdict"]))
    if results != ["PASS", "PASS"]:
        raise SystemExit("RM-37 FAIL")
    print("RM-37 PASS", flush=True)
    print("unscored bond", json.dumps(bonded(), sort_keys=True))
    for charged in (False, True):
        print("exploratory approach", json.dumps(approach(charged), sort_keys=True))


if __name__ == "__main__":
    main()
