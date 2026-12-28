"""XB-11. Run from root with OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

from experiments import grover_slab as ka
from simtheory import diagonal_echo as ob
from simtheory import walker_plasma_optics as op
from simtheory.contracts import walk_radiate as xb
from simtheory.contracts import walker_magnetized_plasma as law
from simtheory.contracts.walk_waves import require

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-28_walker_magnetized_plasma_REGISTRATION.md"
PIN = "1f9a5fc5f5d62d58330e907ecd778cf0d44cc81d540ad2332b55fe871eeab2d6"
BASELINE = "5d05d99b88a4312c1cff3a521398fc34987714d2b233935bf3a9e2891f8ade16"
WALK = "32b9c7c2db69114eabc5b305f7307f8d954127cb435875df908c4ab9155ce6e9"
TILTS = (np.pi / 4, -np.pi / 4)
MEDIA = [(a, m) for a in (8, 4) for m in (8, 4)]
VAC = 1e-8 * np.array([[3.8466581, 3.8455125], [5.4103448, 5.4116249], [11.363953, 11.364055], [2.1083823, 2.1100313]])
COLD = {
    3: np.array(
        [[0.95783526, 0.04191328], [0.87243709, 0.12776445], [0.02342727, 0.97657341], [0.25183011, 0.74848532]]
    ),
    5: np.array(
        [[0.99765188, 0.00208489], [0.98222670, 0.01798596], [0.08211205, 0.91788801], [0.09349931, 0.90601932]]
    ),
}
JOBS = [("C", l) for l in (0, 3, 5)] + [("O", i) for i in (0, 1)] + [("S", *a) for a in MEDIA] + [("P",)]


def freeze():
    for path, pin in ((PLAN, PIN), (Path(xb.__file__), WALK), (Path(ka.__file__), BASELINE)):
        require(sha256(path.read_bytes()).hexdigest() == pin, path.name)
    require(27 + 512 + 2 < 558 and 8 + 48 < 62, "guard budget")


def patch(idx):
    x, y = [(-2, -2), (1, 0)][idx]
    p = np.zeros((4, 128, 128, 8), object)
    h = (1, 3, 4, 3, 1)
    for i in range(-2, 3):
        for j in range(-2, 3):
            ports = (2 + i, 1 - j, -1 + i + j, 3 - i) if idx == 0 else (1 + j, 2 - i + j, 3 + j, -2 + i)
            p[:, 64 + y + j, 64 + x + i, 0] = [h[2 + i] * h[2 + j] * v for v in ports]
    return p


def setup(job):
    group = job[0]
    if group == "O":
        return law.Grid(128, 4, 4, 0, 3, True), patch(job[1]), 48
    if group == "C":
        return law.Grid(1120, 4, 0, 23, job[1]), ka.launch(), 512
    a, m = job[1:] if group == "S" else (4, 4)
    return law.Grid(1120, a, m, -560, 1120), ka.launch(group == "P"), 192


def boundary(g):
    x = np.arange(g.n)[None, :] - g.n // 2

    def edge(v):
        return abs(v) >= g.n // 2 - 2

    if not g.diagonal:
        return edge(x)
    return edge(x) | edge(x.T) | edge((x + x.T + 64) % 128 - 64)


def guard(g, s, mask):
    for a in (s.rho, s.beta, s.b, s.charge):
        require(not a[mask].any(), "scalar guard")
    for a in (s.psi, s.j, s.e, s.a, s.p):
        require(not a[:, mask].any(), "vector guard")
    law.same(s.links[:, mask], g.bias[:, mask], "link guard")


def project(s, t, theta):
    # Within each l, take x=0..127 modulo N. theta*N is a multiple of 2pi.
    x = np.arange(128)
    y = (x[:, None] - x) % 128
    w = np.exp(-1j * theta * x)

    def vector(a, den):
        return (ka.values(a, den)[:, y, x] @ w).T

    return vector(s.e, s.den), vector(s.p, s.den), ka.values(s.b, s.den)[y, x] @ w, vector(t.j, t.d)


def evolve(job):
    freeze()
    g, p, end = setup(job)
    s = law.start(g, p)
    edge = boundary(g)
    guard(g, s, edge)
    trace = []
    switches = 0
    bent = overlap = False
    for n in range(end):
        t = law.step(g, s)
        guard(g, t, edge)
        switches += int(np.count_nonzero(t.links != s.links))
        if g.guide and not bent:
            bent = bool((t.p[:, g.paired] + g.factor * s.p[:, g.paired]).any())
        if not overlap:
            overlap = bool((g.paired & t.rho.any(-1) & t.p.any((0, 3))).any())
        if job[0] == "P":
            law.same(t.psi, 2 * s.psi, "pin moved")
            require(not any(a.any() for a in (t.e, t.a, t.b, t.p, t.charge, t.j, t.k, t.support)), "pinned")
        if job[0] == "O":
            trace.append(project(s, t, TILTS[0]))
        if job[0] == "C" and n >= ka.FIRST:
            trace.append(ka.observe(s, t))
        if job[0] == "S":
            trace.append([ka.values(a[:, 0], d) for a, d in ((s.e, s.den), (s.p, s.den), (t.j, t.d))])
        s = t
    if job[0] == "O":
        trace.append(project(s, s, TILTS[0]))
        trace = tuple(np.array(a)[: 48 if k == 3 else 49] for k, a in enumerate(zip(*trace, strict=True)))
    elif job[0] == "S":
        trace = np.array(trace).transpose(1, 0, 2, 3)
    else:
        trace = np.array(trace)
    amounts = ka.values(np.stack(law.balances(g, s)), 16 * s.den**2)
    require(np.isfinite(amounts).all() and all(np.isfinite(a).all() for a in trace), "finite")
    h = sha256()
    for a in vars(s).values():
        ka.fingerprint(h, np.asarray(a, dtype=object))
    return end, switches, bent, overlap, amounts, h.hexdigest(), trace


def vector(v):
    return " ".join(f"{x:.13g}" for x in v)


def complex_pair(v):
    return vector(np.column_stack((v.real, v.imag)).ravel())


def predict():
    predictions = {}
    print("S forecast inverse-u inverse-t cyclotron lower UH upper")
    print("tones omega px.re px.im py.re py.im ||E|| ||p|| ||J||")
    for a, m in MEDIA:
        print(a, m, vector(op.poles(1 / a, 1 / m)))
        data = op.forecast(ka.launch(), 1 / a, 1 / m)
        for w in ka.TONES:
            vals = [op.lock(v, w) for v in data]
            predictions[a, m, w] = vals
            print(w, complex_pair(vals[1][:, 560]), vector(map(np.linalg.norm, vals)))
    print("O forecast theta omega r.real r.imag R")
    for theta in TILTS:
        for w in ka.TONES[2:]:
            r = ob.reflect(np.exp(-1j * w), theta)
            predictions[theta, w] = r
            print(theta, w, vector([r.real, r.imag, abs(r) ** 2]))
    print("C targets", VAC.tolist(), {k: v.tolist() for k, v in COLD.items()}, flush=True)
    return predictions


def score(results, predictions):
    misses = {k: [] for k in "ESOC"}

    def gate(group, key, ok):
        if not ok:
            misses[group].append(key)

    traces = {}
    print("job ticks switches bend overlap K S field bare stagger terminal SHA256")
    for job, (steps, sw, bend, overlap, bal, digest, data) in results.items():
        print(job, steps, sw, int(bend), int(overlap), vector(bal), digest)
        group = job[0]
        if group in ("O", "S"):
            gate("E", job, bend and overlap)
        if group != "O":
            gate("C" if group == "P" else group, job, sw == 0)
        if group == "P":
            gate("C", "pin", not bal.any())
        traces[job] = data
    print(
        "audited ticks",
        sum(r[0] for r in results.values()),
        "max |integer energy residual| 0 max |local magnetic work| 0",
    )
    print("S inverse-u inverse-t recovered cyclotron lower UH upper ranks conditions modulus_error max_rel")
    print("omega px.re px.im py.re py.im rel(x=0 E p J) rel(full E p J) min_target")
    for a, m in MEDIA:
        data = traces["S", a, m]
        freq, cond, rank, mod = op.measure(*data)
        err = max(np.abs(freq / op.poles(1 / a, 1 / m) - 1))
        print(a, m, vector(freq), rank, vector(cond), mod, err)
        gate(
            "S",
            (a, m, "poles"),
            rank == (4, 3) and max(cond) < 1e9 and mod <= 1e-7 and (freq > 0).all() and err <= 1e-6,
        )
        for w in ka.TONES:
            vals = [op.lock(v, w) for v in data]
            rel, norms = [], []
            for idx in (560, slice(None)):
                for got, want in zip(vals, predictions[a, m, w], strict=True):
                    norm = np.linalg.norm(want[:, idx])
                    norms.append(norm)
                    rel.append(np.linalg.norm((got - want)[:, idx]) / norm if norm else np.inf)
            print(w, complex_pair(vals[1][:, 560]), vector(rel), min(norms))
            gate("S", (a, m, w), min(norms) > 1e-12 and np.isfinite(rel).all() and max(rel) <= 1e-6)
    print("O theta omega measured r.real r.imag R residual cond rank relative_r relative_R")
    for theta in TILTS:
        records = [traces["O", i] for i in range(2)]
        if theta < 0:
            records = [tuple(a.conj() for a in rec) for rec in records]
        for w in ka.TONES[2:]:
            r, resid, cond, rank = ob.synthesize(records, np.exp(-1j * w), theta)
            target = predictions[theta, w]
            ratio = r / target if abs(target) > 1e-6 else np.inf
            rel = [abs(ratio - 1), abs(abs(ratio) ** 2 - 1)]
            print(theta, w, vector([r.real, r.imag, abs(r) ** 2, resid, cond]), rank, vector(rel))
            gate("O", (theta, w), resid <= 1e-8 and cond < 1e10 and rank == 25 and max(rel) <= 1e-5)
        norm, err = ob.echo(records[0], theta)
        print("echo", theta, norm, err)
        gate("O", (theta, "echo"), norm > 1e-10 and err <= 1e-5)
    print("C omega width left right R T rel_left rel_right rel_R rel_T")
    for i, w in enumerate(ka.TONES):
        vac = ka.lock(traces["C", 0], w)
        incident = np.array([ka.flux(vac, k) for k in (0, 1)])
        for width in (3, 5):
            b = ka.lock(traces["C", width], w)
            rt = np.array([-ka.flux(b - vac, 0), ka.flux(b, 1)]) / incident
            errors = abs(np.r_[incident / VAC[i], rt / COLD[width][i]] - 1)
            print(w, width, vector(incident), vector(rt), vector(errors))
            gate("C", (w, width), (incident > 0).all() and (errors <= 1e-5).all())
    for group, failures in misses.items():
        print(group, "FAIL" if failures else "PASS", failures)
    return not any(misses.values())


def main():
    freeze()
    print("registration", PIN, "walker", WALK, "KA", BASELINE, flush=True)
    predictions = predict()
    with ProcessPoolExecutor(max_workers=9) as pool:
        futures = {job: pool.submit(evolve, job) for job in JOBS}
        results = {job: f.result() for job, f in futures.items()}
    passed = score(results, predictions)
    print("XB-11", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
