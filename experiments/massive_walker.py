"""XB-13. Only observers and compatibility checks use earlier experiments."""

import hashlib
import json
import math
import sys
from pathlib import Path

from simtheory.reaction_forecast import shell

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_massive_walker_REGISTRATION.md"
PIN = "bf3e941065fa76fa19c305343ef5d8dc1e5905c59f02f68a1a113b1a82083632"
LEGACY = {
    16: "9180e0ae7c07bd54291963ca0ac284538b55d6e92626c1a8bd27d3b6ae2b8f90",
    32: "659629c7fdbe6c0eb59b691090434f146b89b7b5b9e7bd20f27904a1350ef0c8",
}
STEPS = 240
UNIT = 1 / 256**2


def check(truth, reason):
    if not truth:
        raise ValueError(reason)


def taper(xs):
    weights = [math.sin(math.pi * (j + .5) / len(xs))**4 for j in range(len(xs))]
    return math.fsum(a*b for a, b in zip(xs, weights, strict=True)) / math.fsum(weights)


def frequencies(turns):
    check(len(turns) == STEPS, "incomplete window")
    first, last = taper(turns[:160]), taper(turns[-160:])
    return dict(early=first, late=last, drift=last-first)


def larmor(w):
    a, b = 1., 1 - 4*math.sin(w/2)**2
    check(0 < w <= math.pi/16, "weak forecast")
    for _ in range(16):
        a, b = (a+b)/2, math.sqrt(a*b)
    return 2 * (math.sin(w/2)/2)**2 * math.sin(w)/(4*a)


def electrostatic(phi):
    x, y = (1-math.cos(phi))/4, -math.sin(phi)/4
    return (x*x+y*y)/4 + (.5-1/math.pi)*x*y


def predict(n):
    phi = radiated = 0.
    turns, outgoing, dressed = [], [], []
    for _ in range(STEPS):
        old = electrostatic(phi)
        h = math.floor(256*(1-radiated-old) + .5)
        w = 2*math.atan(h/(256*n))
        power = larmor(w)
        phi += w
        radiated += power
        turns.append(w)
        outgoing.append(power)
        dressed.append(power + electrostatic(phi) - old)
    amp = math.sin(turns[0]/2)/2
    integral = shell([[[amp]], [[1j*amp]]], turns[0], 256)
    err = abs(integral/outgoing[0]-1)
    check(err <= 1e-10, "shell")
    return dict(**frequencies(turns), loss=UNIT*taper(outgoing), with_L=UNIT*taper(dressed),
                unloaded=turns[0], P0=UNIT*outgoing[0], shell_rel=err)


def forecast():
    check(hashlib.sha256(PLAN.read_bytes()).hexdigest() == PIN, "registration drift")
    print("registration_sha256", PIN)
    pred = {str(n): predict(n) for n in (11, 14)}
    record = json.dumps(pred, allow_nan=False, sort_keys=True) + "\n"
    print(record, end="")
    print("forecast_json_sha256", hashlib.sha256(record.encode()).hexdigest(), flush=True)
    return pred


def legacy(q):
    from simtheory.contracts.walk_radiate import Radiator
    from simtheory.walk_radiate9 import freeze, launch

    freeze()
    law = Radiator(q, 96, 0, True)
    state = law.start(launch(q))
    digest = hashlib.sha256()
    for t in range(125):
        if t:
            state = law.step(state)
        check(state.t == t, "legacy clock")
        for v in (state.k, state.re, state.field, state.support, state.total):
            digest.update((" ".join(map(str, v)) + "\n").encode("ascii"))
        if t in (0, 31, 62, 93, 124):
            print(f"XB9 ON q={q} height={t}", flush=True)
    check(digest.hexdigest() == LEGACY[q], "legacy hash")
    print(f"XB9 ON q={q} support=PASS ledger_sha256={digest.hexdigest()}", flush=True)


def score(pred, stats):
    funding = (stats["endpoint"] > 0 and min(stats["outside"]) > 0
               and all(stats["depart"]) and stats["complete"] and stats["unsupported"])
    err = {k: abs(stats[k]-pred[k])/abs(pred[k]) for k in ("early", "late", "drift", "loss")}
    forecast_ok = (funding and stats["loss"] > 0 and stats["drift"] < 0 and pred["drift"] < 0
                   and err["loss"] <= .15 and err["drift"] <= .25 and max(err["early"], err["late"]) <= .02)
    return funding, forecast_ok, err


def measured_turn(a, b):
    from simtheory.contracts.massive_walker import heads

    x, y = (a.D - 4*v for v in heads(a.psi))
    u, v = (b.D - 4*v for v in heads(b.psi))
    check(x*x+y*y == a.D*a.D and u*u+v*v == b.D*b.D, "orbit")
    # Bound the arguments before conversion to binary64.
    w = math.atan2((x*v-y*u)/(a.D*b.D), (x*u+y*v)/(a.D*b.D))
    check(0 < w <= math.pi/16, "guide window")
    return w


def observe(n, mode):
    from simtheory.contracts.massive_walker import audit_full, heads, start, step

    state = start(n, mode)
    audit_full(state)
    depart = [None, None, None]
    turns, loss = [], []
    debits = credits = 0
    peak = 0.
    digest = hashlib.sha256()
    ref_hash = hashlib.sha256()
    A, B, N = 1, 0, 1
    ref0 = (0, 2)
    nonzero = False
    for t in range(1, STEPS+1):
        prev = state
        state = step(prev)
        s = state
        check(s.t == t, "clock")
        turns.append(measured_turn(prev, s))
        den = 4*s.D**2
        k = s.k/den
        peak = max(peak, 2*UNIT*(s.field/den))
        loss.append(-UNIT*(s.work/den))
        debits += int(s.work < 0)
        credits += int(s.work > 0)
        nonzero |= any(s.mobile)
        # Analytic unloaded solution (n+i)^t, omitting any common factor.
        A, B = n*A-B, A+n*B
        N *= n*n+1
        ref = (2*A, 2*B, A+B, B-A)
        r = (ref[1]**2, 2*ref[3]**2)
        dj = tuple(x-(n*n+1)*y for x, y in zip(r, ref0, strict=True))
        ref0 = r
        flags = [any(u*u*8*N != v*v*s.D or u*v < 0 for u,v in zip(s.psi, ref, strict=True))]
        for vector, want in [(heads(s.psi), r), (s.mobile, dj if mode != "neutral" else (0, 0))]:
            flags.append(any(u*8*N != v*s.D for u,v in zip(vector, want, strict=True)))
        for z, flag in enumerate(flags):
            if flag and depart[z] is None:
                depart[z] = t
        for value in (*ref, N):
            ref_hash.update((hex(value)+"\n").encode())
        if mode != "live":
            check(not any(flags) and s.k == den, "unloaded control")
        if mode in ("neutral", "frozen"):
            check(not any(s.current) and not s.work and not s.field and not s.e.any() and not s.b.any(),
                  "zero control")
        if mode == "live":
            check(s.supply == 0 and prev.k*(s.D//prev.D)**2-s.k == -s.work, "support off")
        for value in (t, s.D, *s.psi, *s.mobile, *s.current, s.k, s.supply, s.field, s.work,
                      *s.outside, *s.matter, *s.field_p, *s.mount):
            digest.update((hex(value)+"\n").encode())
        if t % 40 == 0 or t in (1, 2, 3):
            print(f"{n} {mode} t={t} K={k:.12f} H={s.field/den:.12f} S={s.supply/den:.12f} "
                  f"R8={s.outside[0]/den:.12f} R16={s.outside[1]/den:.12f} (g^2)", flush=True)
    if mode == "powered":
        check(s.field > 0 and s.field+s.supply == den, "powered endpoint")
    check(nonzero == (mode != "neutral"), "mobile coupling")
    return dict(**frequencies(turns), loss=taper(loss), endpoint=UNIT*((den-s.k)/den)/STEPS,
                outside=[UNIT*(z/den) for z in s.outside], depart=depart, debits=debits, credits=credits,
                peak_2H=peak, max_turn=max(turns), min_turn=min(turns), complete=s.t == STEPS,
                unsupported=mode == "live" and s.supply == 0, ledger_sha256=digest.hexdigest(),
                free_sha256=ref_hash.hexdigest())


def label(ok):
    return "PASS" if ok else "FAIL"


def main(args):
    pred = forecast()
    if args == ["forecast"]:
        return
    if args and args[0] == "legacy":
        legacy(int(args[1]))
        return
    full = not args or args == ["all"]
    if full:
        for q in LEGACY:
            legacy(q)
    decisions = []
    for n in ((11, 14) if full else (int(args[0]),)):
        refs = set()
        for mode in (("neutral", "frozen", "powered", "live") if full else args[1:]):
            try:
                stats = observe(n, mode)
            except ArithmeticError as err:
                if str(err) != "overdraw" or mode != "live":
                    raise
                print(n, "overdraw funding=FAIL forecast=FAIL")
                decisions.append((False, False))
                continue
            print(n, mode, json.dumps(stats, sort_keys=True, allow_nan=False))
            refs.add(stats["free_sha256"])
            if mode == "live":
                funding, passed, errors = score(pred[str(n)], stats)
                print(n, "relative_errors", json.dumps(errors, sort_keys=True),
                      "funding="+label(funding), "forecast="+label(passed), flush=True)
                decisions.append((funding, passed))
            else:
                print(n, mode, "PASS", flush=True)
        check(len(refs) == 1, "free histories")
    if full:
        print("both funding="+label(all(a for a,b in decisions)),
              "forecast="+label(all(b for a,b in decisions)))


if __name__ == "__main__":
    main(sys.argv[1:])
