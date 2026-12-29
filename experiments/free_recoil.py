"""XB-15. Run from repository root with PYTHONPATH=src:."""

import argparse
import json
import math
from fractions import Fraction as R
from hashlib import sha256

from simtheory.contracts import free_recoil as law
from simtheory.recoil_forecast import forecast

A = (R(-660, 3631696), R(-1331, 3631696))
C = (R(11, 16*122**2), R(-11, 16*122**2))
PEAK8 = R("0.1064452839")


def emit(**data) -> None:
    print(json.dumps(data, sort_keys=True, allow_nan=False), flush=True)


def numbers(pair) -> list[float]:
    return [float(x) for x in pair]


def terminal(s: law.State) -> dict:
    return dict(t=s.t, P=numbers(s.P), v=[float(p/s.M) for p in s.P], T=float(s.T), H=float(s.H),
                X=numbers(s.X), loss=float(s.Q**2-s.k), k=float(s.k), work=float(s.work))


def cut(s: law.State) -> dict:
    i = len(s.b)//2
    a, b = slice(i-8, i+8), slice(i-7, i+9)
    f = s.b[a, a]
    x, y = s.e
    px = 2*(f*(y[a, a]+y[a, b])).sum()
    py = -2*(f*(x[a, a]+x[b, a])).sum()
    inside = R(px, s.F**2), R(py, s.F**2)
    outside = tuple(p-u for p, u in zip(s.field_p, inside, strict=True))
    law.check(all(s.P[k]+inside[k] == -outside[k] for k in (0, 1)), "dressed cut")
    return {"inside": numbers(inside), "outside": numbers(outside),
            "bare_equals_minus_outside": inside == law.ZERO}


def record(digest, s: law.State) -> None:
    row = [s.t, s.h, s.D, s.F, *s.psi]
    for v in (*s.X, *s.P, s.T, s.k, s.H, s.work, s.exterior, *s.field_p, s.support):
        row.extend((v.numerator, v.denominator))
    for key, value in sorted(s.j.items()):
        row.extend((*key, value))
    digest.update((" ".join(map(hex, row))+"\n").encode("ascii"))


def matches(s: law.State, target: law.Vec) -> bool:
    mass = 16*s.Q**2
    return (s.P == target and all(s.P[i]/s.M == target[i]/mass for i in (0, 1))
            and s.T == (target[0]**2+target[1]**2)/(2*mass))


def run(Q: int, mode: str, fc: dict) -> bool:
    s = law.start(Q, mode)
    tag = mode + str(Q)
    release = law.RELEASE[mode]
    digest = sha256()
    failures: dict[str, int] = {}
    heights: list[int] = []
    ts: list[float] = []
    v2: list[float] = []
    peak = R(0)
    at = 0
    changed = 0
    least = 4096
    u, v = 1, 0
    info: dict = {}
    checked = {2, 3, 216, 217, law.END[mode]}

    def gate(ok: bool, why: str) -> None:
        if not ok:
            failures.setdefault(why, s.t)

    for t in range(1, law.END[mode]+1):
        old, s = s, law.step(s)
        gate(s.t == t and s.support == 0 and s.k+s.H+s.T == Q*Q, "clock or energy")
        gate(all(s.X[i] == old.X[i]+old.P[i]/(16*Q*Q) for i in (0, 1)), "drift")
        record(digest, s)
        if t in checked or mode == "pulse" or t > 217:
            law.audit(s)
            heights.append(t)
        if t == 2 and mode != "neutral":
            gate(old.H == R(1, 976) and old.P == law.ZERO and s.h == 4096 and matches(s, A), "cold")
            info["cold"] = terminal(s)
        if t >= release:
            gate(s.psi == law.RAY and s.D == 8 and s.H > 0 and s.P != law.ZERO, "release")
            gate(not law._div(s.e).any() and s.P == tuple(-p for p in s.field_p), "emission")
            if t == release:
                info["release"] = terminal(s)
            else:
                gate(not s.j and s.work == 0 and (s.P, s.T, s.k, s.H) ==
                     (old.P, old.T, old.k, old.H), "coast")
            if mode == "pulse":
                gate(matches(s, C) and all(s.X[i] == (A[i]+(t-3)*C[i])/(16*Q*Q) for i in (0, 1)),
                     "pulse prediction")
            continue
        u, v = 11*u-v, u+11*v
        reference = (2*u, 2*v, u+v, v-u)
        same = all(a*a*8*122**t == b*b*s.D and a*b >= 0
                   for a, b in zip(s.psi, reference, strict=True))
        if mode in ("frozen", "neutral"):
            gate(s.h == 4096 and s.register == Q*Q and same, "unloaded control")
        if mode == "neutral":
            gate(not s.j and not s.e.any() and not s.b.any() and s.X == s.P == law.ZERO
                 and s.T == s.work == s.H == 0 and s.k == Q*Q, "null")
        if mode == "live":
            gate(s.h == (4096*old.k/(Q*Q)+R(1, 2))//1, "turn")
            if t == 3:
                # Every stationary Born current is supported on the two pivot links.
                snap = law.snapshot(s.X)
                info["tick3"] = [snap, len(s.j)]
                gate(snap != (0, 0) and any(x or y for _, x, y in s.j), "translated current")
            if not changed and s.h < 4096:
                changed = t
                loss = Q*Q-old.k
                info["first"] = [t, s.h, float(loss)]
                gate(0 < loss < PEAK8 and not same, "resolved readback")
            elif not changed:
                gate(same, "premature difference")
        if Q*Q-s.k > peak:
            peak, at = Q*Q-s.k, t
        least = min(least, s.h)
        ts.append(float(s.T))
        v2.append(float((s.P[0]**2+s.P[1]**2)/s.M**2))
        if t == 216:
            info.update(endpoint=terminal(s), cut8=cut(s))
            gate(mode == "neutral" or s.k < Q*Q, "loss")
            if mode == "frozen":
                gate(s.P != law.ZERO, "frozen recoil")
        if t % 54 == 0:
            emit(progress=tag, t=t, bits=s.F.bit_length())
    if mode == "live":
        gate(changed > 0 and peak > 0 and len(ts) == 216, "resolved")
        pred = fc["rows"][str(Q)]
        for key, obs in (("rms", math.sqrt(math.fsum(v2)/216)), ("mean_T", math.fsum(ts)/216)):
            info[key] = [obs, obs/pred[key]-1]
            gate(0.9*pred[key] <= obs <= 1.1*pred[key], key)
    emit(row=tag, final=terminal(s), min_h=least, peak=[at, float(peak)], full=heights,
         transcript=digest.hexdigest(), failures=failures, **info)
    return not failures


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("modes", nargs="*", help="live, pulse, frozen, neutral (default all)")
    args = parser.parse_args()
    modes = args.modes or list(law.END)
    law.check(len(set(modes)) == len(modes) and set(modes) <= law.END.keys(), "mode list")
    fc = forecast()
    emit(forecast=fc, ruleset=law.RULE)
    verdicts = [run(q, m, fc) for m in modes for q in (4, 8)]
    emit(scope="overall" if len(modes) == 4 else modes, physics="PASS" if all(verdicts) else "FAIL")
    if not all(verdicts):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
