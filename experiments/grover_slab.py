"""XB-10b. From the root run PYTHONPATH=src:. python -m experiments.grover_slab."""

from __future__ import annotations

import cmath
import math
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

import numpy as np

from simtheory.contracts import grover_slab as law
from simtheory.contracts.walk_waves import require
from simtheory.grover_slab import (
    PLAN as PLAN,
    PIN as PIN,
    freeze as _freeze,
    FROZEN as FROZEN,
    TONES as TONES,
    N as N,
    FIRST as FIRST,
    END as END,
    SLAB as SLAB,
    JOBS as JOBS,
    LAUNCH as LAUNCH,
    launch as launch,
    guard as guard,
    values as values,
    fingerprint as fingerprint,
    observe as observe,
    predict as predict,
    lock as lock,
    flux as flux,
)


def freeze():
    _freeze(PLAN)


def evolve(job):
    freeze()
    length, m, dark = job
    g = law.Grid(N, SLAB, length, m)
    s = law.start(g, launch(dark))
    bias = g.bias
    guard(g, s)
    h, end = sha256(), sha256()
    trace = []
    responded = False
    switches = 0
    for n in range(END):
        t = law.step(g, s)
        guard(g, t)
        switches += int(np.count_nonzero(t.links != s.links))
        responded |= bool(t.p.any())
        if dark:
            law.same(t.psi, 2 * s.psi, "pin motion")
            require(not any(a.any() for a in (t.e, t.b, t.a, t.j, t.p, t.heat, t.charge, t.support)), "pin")
        if not m:
            require(not t.heat.any(), "lossless")
        if n >= FIRST:
            trace.append(observe(s, t))
        # With a fixed launch and frozen deterministic hop, the complete
        # sequence of link powers determines the entire walker history.
        h.update((t.links - bias).astype("i1").tobytes())
        s = t
    require(responded == bool(length and not dark), "response")
    for a in (s.psi, s.rho, s.beta, s.j, s.links, s.k, s.e, s.b, s.a, s.p, s.charge,
              s.heat, s.support, s.total):
        fingerprint(end, a)
    ac = law.balances(g, s)
    amounts = values(np.stack(ac), 8 * s.den**2)
    require(np.isfinite(amounts).all(), "accounts")
    return job, np.array(trace), h.hexdigest(), end.hexdigest(), amounts, switches


def score(results):
    misses = {"shared": [], "C": [], "H": []}

    def gate(group, key, ok):
        if not ok:
            misses[group].append(key)

    traces = {}
    print("L m pinned ticks switches K S Yee bare stagger heat  link-history-sha256 terminal-arrays-sha256")
    history = results[0][2]
    for job, trace, h, digest, bal, changes in results:
        length, m, dark = job
        print(*job, END, changes, *(f"{a:.12g}" for a in bal), h, digest)
        require(trace.shape == (END - FIRST, 31) and np.isfinite(trace).all(), "trace")
        gate("shared", (job, "links"), changes == 0 and (dark or h == history))
        if dark:
            gate("shared", (job, "pinned"), not trace.any())
            continue
        if m:
            gate("H", (job, "heat"), bal[-1] > 0)
        traces[length, m] = trace

    for w in TONES:
        vac = lock(traces[0, 0], w)
        left, right = flux(vac, 0), flux(vac, 1)
        k = 2 * math.asin(2 * math.sin(w / 2))
        transfer = abs(vac[5] / vac[4] - cmath.exp(8j * k))
        leak = max(abs(vac[11:])) / abs(vac[4])
        print("vacuum omega Fleft Fright ratio_error transfer_error J_ratio")
        print(w, *(f"{a:.12g}" for a in (left, right, abs(right / left - 1), transfer, leak)))
        gate("shared", (w, "incident"), min(left, right) > 1e-13)
        gate("shared", (w, "propagation"), abs(right / left - 1) <= .02 and transfer <= .03)
        gate("shared", (w, "leak"), leak <= .003)
        prev_a = float("inf")
        cold_t = {}
        print("L m R0 T0 A0 Alinear R T A left_net closure left_error dR relT relA relLinear")
        for length, m in ((3, 0), (5, 0), (5, 256), (5, 512), (5, 1024)):
            a = lock(traces[length, m], w)
            r = -flux(a - vac, 0) / left
            t = flux(a, 1) / right
            net = flux(a, 0) / left
            nu = 1 / m if m else 0
            heat = .125 * (1 - (1 - nu)**2) * np.sum(abs(a[6:6 + length])**2) / left
            r0, t0, a0, _ = predict(w, length, nu)
            al = nu * predict(w, length)[3]
            dif = (abs(1 - r - t - heat), abs(net - t - heat), abs(r - r0),
                   abs(t / t0 - 1), abs(heat / a0 - 1) if m else 0, abs(heat / al - 1) if m else 0)
            vals = (r0, t0, a0 if m else 0, al, r, t, heat, net, *dif)
            print(length, m, *(f"{a:.12g}" for a in vals))
            tag = (w, length, m)
            group = "H" if m else "C"
            gate(group, (*tag, "finite"), np.isfinite(vals).all())
            for label, err, bound in zip(("closure", "left", "R", "T", "A", "slope"),
                                         dif, (.02, .02, .02, .05, .04, .06), strict=True):
                gate(group, (*tag, label), err <= bound)
            if m:
                gate("H", (*tag, "monotone"), 0 < heat < prev_a)
                prev_a = heat
            else:
                cold_t[length] = t
                if w > .50536:
                    gate("C", (*tag, "above"), t > .65)
                elif length == 5:
                    gate("C", (*tag, "below"), r > .95 and t < cold_t[3])
    for group in ("C", "H"):
        failed = misses["shared"] + misses[group]
        print(group, "FAIL" if failed else "PASS", failed)
    return not any(misses.values())


def main():
    freeze()
    print("registration", PIN, "XB-9", FROZEN, flush=True)
    print("N first end support margin", N, FIRST, END, N // 2 - 2 - (27 + END + 2), flush=True)
    with ProcessPoolExecutor(max_workers=7) as pool:
        results = list(pool.map(evolve, JOBS))
    print("exact transitions", END * len(results), "max absolute ledger residual 0")
    passed = score(results)
    print("physics", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
