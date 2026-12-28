"""XB-10b. From the root run PYTHONPATH=src:. python -m experiments.grover_slab."""
from __future__ import annotations

import cmath
import math
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory.contracts import grover_slab as law
from simtheory.contracts import walk_radiate as xb
from simtheory.contracts.walk_waves import require

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_grover_slab_REGISTRATION.md"
PIN = "28fb4a050075229e21bb8f0455695a8e910075a9ddb1212b5183c2300a379367"
FROZEN = "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"
TONES = (.318332, .435702, .754034, .965094)
N, FIRST, END, SLAB = 1120, 192, 512, 23
JOBS = ((0, 0, False), (3, 0, False), (5, 0, False), (5, 256, True),
        (5, 256, False), (5, 512, False), (5, 1024, False))

LAUNCH = (
    (30, -116, -106, -12, -40, -19, -25, 46),
    (480, -1343, -972, 78, -382, -149, -411, 483),
    (3623, -8950, -5227, 1485, -2333, -677, -3473, 2751),
    (17927, -43020, -20433, 10486, -10945, -2685, -20433, 10486),
    (68330, -170669, -64662, 51536, -45111, -10486, -97589, 27955),
    (211129, -602118, -172533, 206235, -176851, -43020, -413896, 35128),
    (421125, -1714497, -328960, 617332, -603990, -170669, -1441530, -156491),
    (49858, -3440939, -307879, 1146106, -1603586, -602118, -3736873, -1146106),
    (-2587970, -3664153, 112580, 597704, -2713337, -1714497, -6245446, -3231285),
    (-6979546, 630679, 177346, -1691880, -1240436, -3440939, -5004549, -3490015),
    (-5979467, 6159990, -170731, -820582, 4729845, -3664153, 311969, 1985924),
    (2343276, 5870992, 2152101, 6159990, 7923063, 630679, 2152101, 6159990),
    (10320740, 1932363, 2869416, -828682, 1675264, 6159990, -1624047, 11676862),
    (3566753, -277978, 4861754, 9382971, -8279512, 5870992, 2128980, -6650197),
    (623856, -509490, 8185, 1090626, -3926773, 1932363, 521821, -1303381),
    (-216609, -251602, -771665, 136963, -1557803, -277978, 247315, -136963),
    (-182781, -85389, -462855, 54186, -349930, -509490, 2044, 138382),
    (-72235, -24280, -164814, 39034, -37523, -251602, -44055, 81725),
    (-21986, -6494, -44605, 18277, 4901, -85389, -26023, 26585),
    (-6055, -1801, -10351, 6494, 3804, -24280, -10351, 6494),
    (-1430, -490, -1917, 1746, 1097, -5543, -3094, 1095),
    (-257, -116, -245, 323, 170, -901, -651, 83),
    (-30, -15, -16, 32, 10, -84, -79, -6),
)


def freeze():
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "registration changed")
    require(sha256(Path(xb.__file__).read_bytes()).hexdigest() == FROZEN, "XB-9 changed")
    require(27 + END + 2 < N // 2 - 2, "light cone")


def launch(pinned=False):
    p = np.zeros((4, 1, N, 8), object)
    if pinned:
        p[1, 0, N // 2, 0], p[3, 0, N // 2, 0] = 1, -1
    else:
        for x, row in enumerate(LAUNCH, N // 2 - 11):
            for i in range(4):
                p[i, 0, x, 0], p[i, 0, x, 4] = row[2 * i:2 * i + 2]
    return p


def guard(g, s):
    for a in (s.psi, s.rho, s.beta, s.j, s.e, s.b, s.a, s.p, s.charge, s.heat, s.links - g.bias):
        axis = -2 if a is not None and a.ndim >= 3 and a.shape[-1] in (4, 8) else -1
        require(not a.take([0, 1, -2, -1], axis=axis).any(), "guard")


def values(a, d):
    mid, _ = xb.embedding(16, 128)
    return np.asarray((a @ mid) / (d << 128), float)


def fingerprint(h, a):
    """Canonical signed binary integers with length prefix, fixed shape/order."""
    buf = bytearray()
    for x in a.flat:
        x = int(x)
        size = (x.bit_length() + 8) // 8
        buf.extend(size.to_bytes(2, "little"))
        buf.extend(x.to_bytes(size, "little", signed=True))
    h.update(buf)


def observe(s, t):
    # Two cut fluxes, old Y for the transfer, old centered y momenta,
    # then both current components including all x between the cuts.
    i = N // 2 + np.array([20, 28])
    j = slice(N // 2 + SLAB, N // 2 + SLAB + 5)
    strip = slice(N // 2 + 20, N // 2 + 30)
    old = values(s.e[1, 0, i + 1], s.den)
    return np.r_[values(t.b[0, i], t.den), old + values(t.e[1, 0, i + 1], t.den),
                 old, values(2 * s.p[1, 0, j] - s.e[1, 0, j], 2 * s.den),
                 values(t.j[:, 0, strip], t.d).ravel()]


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


def predict(w, length, nu=0.0):
    """Right-to-left matching. Return R, T, A and (at zero rate) dA/dnu."""
    z = cmath.exp(-1j * w)
    k = 2 * math.asin(2 * math.sin(w / 2))
    v = cmath.exp(1j * k)
    c = 2 + 4 * (z - 1)**2 / z + (1 - nu / 2) * (z - 1) / (z - 1 + nu)
    a, b = 1, v
    power = 0.0
    for _ in range(length):
        power += abs(a)**2
        a, b = c * a - b, a
    inc = (b - a / v) / (v - 1 / v)
    r, t = abs(a / inc - 1)**2, abs(1 / inc)**2
    return r, t, 1 - r - t, power * t / (2 * math.tan(w / 2) * math.sin(k))


def lock(data, w):
    ns = np.arange(FIRST, END)
    weight = np.sin(np.pi * (ns - FIRST) / (END - FIRST - 1))**6
    weight /= weight.sum()
    return 2 * (weight * np.exp(1j * w * ns)) @ (data - weight @ data)


def flux(a, i):
    return (a[i] * a[i + 2].conjugate()).real / 2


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
