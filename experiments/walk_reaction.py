"""XB-12. Run with PYTHONPATH=src from repository root. See run note."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

from simtheory.contracts.dipole_recoil import Dipole
from simtheory.contracts.walk_waves import require
from simtheory.radiate_metrics import XB7
from simtheory.reaction_forecast import forecast, point
from simtheory.walk_landau7 import angles

PIN = "62383398f4806cb1d9aad445135e38cbeb0555767c0957ef8b467e397119027f"
PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_walk_reaction_REGISTRATION.md"
OLD = {
    16: "9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90",
    32: "659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8",
}


def status(ok):
    return "PASS" if ok else "FAIL"


def freeze(path=PLAN):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == PIN, "registration mismatch")


def predictions():
    data = {}
    for q in (16, 32):
        w = math.tau / XB7[q][0]
        a, b = point(w)
        coarse, fine = forecast(q, 128), forecast(q)
        require(fine > 0 and abs(coarse / fine - 1) <= 1e-8 and abs(b / a - 1) <= 1e-8, "shell")
        levels = 256 * np.sin(angles(1, q)[:2])**2
        pop = float(0.5 - 124 * fine / (levels[1] - levels[0]))
        data[f"N{q}"] = dict(power=fine, coarse=coarse, point=a, point_shell=b, p1=pop,
                             frequency=w / math.tau, drift=0.0, levels=levels.tolist())
    for bias in (20, 15):
        kinetic = 32.0
        steps = []
        for _ in range(128):
            s = kinetic / 32
            w = 2 * math.atan(bias * (1 + (1-s)/2) / 128)
            steps.append(w)
            f, check = point(w)
            require(abs(check / f - 1) < 1e-8, "dipole coefficient")
            kinetic -= 2 * f * s * math.cos(w / 2)**2
        early, late = (sum(w) / 32 for w in (steps[:32], steps[-32:]))
        drift = late - early
        data[f"D{bias}"] = dict(power=(32 - kinetic)/128, k128=kinetic, early=early, late=late,
                               drift=drift, cycles_drift=drift/math.tau)
    record = (json.dumps(data, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
    print("registration_sha256", PIN)
    print(record.decode("ascii"), end="")
    print("forecast_sha256", hashlib.sha256(record).hexdigest(), flush=True)
    return data


def boundary(e0, e1, b1, r, scale):
    """9g outward numerator in units 1/(4*d_new^2), common tail indexing.

    East/north/west/south inside face columns or rows end at r-1, -r.
    The shared link lies on r or -r. M uses the new denominator.
    """
    c = len(b1) // 2
    require(1 <= r < c, "cut")
    s = slice(c-r, c+r)
    total = 0
    for i, sign in ((c+r, 1), (c-r, -1)):
        ey = scale * e0[1, s, i] + e1[1, s, i]
        ex = scale * e0[0, i, s] + e1[0, i, s]
        bx, by = b1[s, i-1] + b1[s, i], b1[i-1, s] + b1[i, s]
        if b1.ndim == 2:
            total += sign * (ey @ bx - ex @ by)
        else:
            from simtheory.contracts.walk_radiate import dot
            total += sign * (dot(ey, bx) - dot(ex, by))
    return total


def dipole(bias, pred):
    live, free = Dipole(bias, 1), Dipole(bias, 0)
    fl = {8: 0, 16: 0}
    history = hashlib.sha256()
    turned = changed = False
    steps = []
    for t in range(1, 129):
        e, d, v, v0, d0 = live.e, live.d, live.v, free.v, free.d
        live.step()
        free.step()
        require(live.t == free.t == t and free.kinetic == 64 * free.d**2 and
                not free.field and not free.work and not free.e.any() and not free.b.any(), "g=0")
        for k, sign in ((0, -1), (1, 1)):
            require(128 * (free.v[k]*d0 - v0[k]*free.d) ==
                    sign*bias * (free.v[1-k]*d0 + v0[1-k]*free.d), "free rotation")
            turned |= live.v[k]*free.d != free.v[k]*live.d
            changed |= ((live.v[k]*d + v[k]*live.d) * (free.d*d0) !=
                        (free.v[k]*d0 + v0[k]*free.d) * (live.d*d))
        a, b = (complex(x[0]/den, x[1]/den) for x, den in ((v, d), (live.v, live.d)))
        z = b * a.conjugate()
        require(abs(z) > 0, "undefined phase")
        steps.append(math.atan2(z.imag, z.real))
        scale = live.d // d
        for r in fl:
            fl[r] = fl[r]*scale**2 + boundary(e, live.e, live.b, r, scale)
        for n in (t, live.d, *live.v, *live.z, live.field, live.kinetic, live.work,
                  *live.pfield, *live.support, *fl.values(), free.d, *free.v):
            history.update((hex(n)+"\n").encode("ascii"))
        if t in (1, 32, 64, 96, 128):
            print(f"D{bias} t={t} K={live.kinetic/(2*live.d**2):.12g} "
                  f"H={live.field/(2*live.d**2):.12g} level={live.level}", flush=True)
    rate = (32 - live.kinetic/(2*live.d**2))/128
    early, late = sum(steps[:32])/32, sum(steps[-32:])/32
    drift = late - early
    fluence = [f/(4*live.d**2) for f in fl.values()]
    pe, de = abs(rate/pred["power"]-1), abs(drift/pred["drift"]-1)
    ok = (rate > 0 and pe <= 0.20 and drift > 0 and de <= 0.30 and
          min(fl.values()) > 0 and turned and changed)
    print(f"D{bias} free=PASS ticks=128 joint=PASS return_v={turned} return_j={changed} "
          f"rate={rate:.12g} early={early:.12g} late={late:.12g} drift={drift:.12g} "
          f"cycles_drift={drift/math.tau:.12g} rate_err={pe:.9g} drift_err={de:.9g} "
          f"fluence8_16={fluence} sha256={history.hexdigest()} verdict={status(ok)}", flush=True)
    return bool(ok)


def fit(c):
    a = np.column_stack((c[:-1], np.ones(len(c)-1)))
    (u, _), _, rank, _ = np.linalg.lstsq(a, c[1:], rcond=None)
    require(rank == 2 and abs(u) > 0, "degenerate orbit")
    return abs(float(np.angle(u))) / math.tau


def witness(q):
    from simtheory.contracts.walk_reaction import rectangle

    a, b, c = rectangle(q)
    length = 2*(q+2)
    ok = (a.d == length and c.d == 16*a.d and np.array_equal(c.psi, 4*a.psi)
          and np.array_equal(a.links, b.links) and np.array_equal(a.links, c.links)
          and not b.field[1:].any() and not c.field[1:].any()
          and b.field[0]*length == 8*4*b.d**2 and c.field[0]*length**2 == 8*q*4*c.d**2)
    print(f"O{q} L={length} H1={b.field[0]}/{4*b.d**2} H2={c.field[0]}/{4*c.d**2} "
          f"recurrence_and_energy={status(ok)}", flush=True)
    return bool(ok)


def cold_check(law, a, b):
    from simtheory.contracts.walk_radiate import embedding
    from simtheory.contracts.walk_reaction import Unfunded, advance, same, sum_grid

    try:
        proposal = advance(law, a, funded=False)
    except Unfunded:
        denied = True
    else:
        same(proposal.s.psi, b.s.psi, "same first proposal")
        denied = False
    x = b.s
    mid, err = embedding(law.q, 112)
    positive = x.field @ mid > abs(x.field) @ err
    zero = np.array_equal(sum_grid(b.m), 4*sum_grid(a.m))
    same(x.links, a.s.links, "cold phase")
    same(x.e, -x.j, "cold electric")
    same(x.b, np.zeros_like(x.b), "cold magnetic")
    print(f"N{law.q} denied={denied} delta_M_zero={zero} H1_positive={positive} "
          f"field_numerator={x.field.tolist()} denominator={4*x.d**2}", flush=True)
    return denied, bool(positive and zero and denied)


def control(q):
    from simtheory.contracts.walk_radiate import Radiator
    from simtheory.contracts.walk_reaction import neutral
    from simtheory.walk_radiate9 import launch

    return neutral(Radiator(q, 96, 0, True), launch(q), 124)


def native_score(pred, accepted, rate, a, b, outgoing):
    target = pred["frequency"]
    return (accepted == 124 and 0 <= pred["p1"] <= 1 and rate > 0 and
            abs(rate/pred["power"] - 1) <= .25 and abs(a-b) <= .02*target and
            max(abs(a-target), abs(b-target)) <= .1*target and outgoing > 0)


def native(q, pred):
    from concurrent.futures import ProcessPoolExecutor

    from simtheory.contracts.walk_radiate import Radiator, hop, shifts, weights
    from simtheory.contracts.walk_reaction import advance, begin, same, sum_grid
    from simtheory.walk_radiate9 import account, launch, physical

    loop_ok = witness(q)
    law = Radiator(q, 96, 0, True)
    state = begin(law, launch(q))
    m0 = sum_grid(state.m)
    initial = float(physical(m0, 4*state.s.d))
    yy, xx = np.indices((96, 96)) - 48
    centres = []
    old, new = hashlib.sha256(), hashlib.sha256()
    fluence = np.zeros(q//4, dtype=object)
    first = returned = None
    accepted = 0
    ref = None
    with ProcessPoolExecutor(max_workers=1) as pool:
        check = pool.submit(control, q)
        for t in range(125):
            if t:
                prev = state
                state = advance(law, prev, funded=True)
                if t == 1:
                    denied, cold = cold_check(law, prev, state)
                elif not denied:
                    # While admitted, bank is identically zero. The first
                    # nonzero site is exactly the funded=False rejection.
                    denied = bool(state.bank.any())
                if not denied:
                    accepted += 1
                if first is None and not np.array_equal(state.s.links, law.bias):
                    first, ref = t, prev.s.psi
                if first is not None and returned is None and t <= first+4:
                    ref = hop(ref, shifts(law.bias))
                    if not np.array_equal(4*weights(ref).sum(0), state.s.rho):
                        returned = t
                fluence = 16*fluence + boundary(prev.s.e, state.s.e, state.s.b, 16, 4)
            s = state.s
            m, reserve = sum_grid(state.m), sum_grid(state.bank)
            centres.append((physical(s.rho, 4*s.d) * (xx+1j*yy)).sum())
            for v in (s.k, s.re, s.field, s.support, s.total):
                old.update((" ".join(map(str, v)) + "\n").encode("ascii"))
            for v in (m, s.field, reserve, state.total, state.pw, state.pf, state.mount, fluence):
                new.update((" ".join(map(str, v.flat)) + "\n").encode("ascii"))
            if t in (0, 1, 31, 62, 93, 124):
                signed, _, field, apparatus = account(s)
                mech = float(physical(m, 4*s.d))
                support = float(physical(reserve, 4*s.d**2))
                print(f"N{q} t={t} M={mech:.12f} H={field:.12f} bank_change={support:+.12f} "
                      f"old_K={signed:+.11f} old_S={apparatus:+.11f}", flush=True)
        same(m0, check.result(), "neutral preparation")
    require(old.hexdigest() == OLD[q], "XB-9 reproduction")
    require(first == {16: 11, 32: 16}[q] and returned is not None and first < returned <= first+4, "return")
    a, b = fit(centres[:63]), fit(centres[62:])
    rate = (initial - mech)/124
    outgoing = float(physical(fluence, 4*s.d**2))
    ok = native_score(pred, accepted, rate, a, b, outgoing)
    label = "supported_only" if denied else "both"
    print(f"N{q} XB9=PASS first_link={first} first_rho={returned} neutral=PASS ticks=124 "
          f"old_sha256={old.hexdigest()} joint_sha256={new.hexdigest()}")
    print(f"N{q} {label} rate={rate:.12g} f1={a:.12g} f2={b:.12g} drift={b-a:.12g} "
          f"fluence16={outgoing:.12g} unsupported_ticks={accepted} damping={status(ok)} O={status(loop_ok and cold)}",
          flush=True)
    return ok, loop_ok and cold


def main(mode):
    freeze()
    pred = predictions()
    if mode == "forecast":
        return
    if mode in ("all", "D15", "D20"):
        ds = [dipole(b, pred[f"D{b}"]) for b in (20, 15) if mode in ("all", f"D{b}")]
        if mode == "all":
            print("companion", status(all(ds)))
    if mode in ("all", "N16", "N32"):
        ns = [native(q, pred[f"N{q}"]) for q in (16, 32) if mode in ("all", f"N{q}")]
        if mode == "all":
            print("primary", status(all(n for n, o in ns)), "obstruction", status(all(o for n, o in ns)))
    require(mode in ("all", "N16", "N32", "D15", "D20"), "unknown mode")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
