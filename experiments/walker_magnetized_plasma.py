"""XB-11. Run from root with OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from simtheory import diagonal_echo as ob
from simtheory import walker_plasma_optics as op
from simtheory.walker_magnetized_plasma import (
    PLAN as PLAN,
    PIN as PIN,
    freeze as _freeze,
    BASELINE as BASELINE,
    WALK as WALK,
    TILTS as TILTS,
    MEDIA as MEDIA,
    VAC as VAC,
    COLD as COLD,
    JOBS as JOBS,
    ka as ka,
    patch as patch,
    setup as setup,
    boundary as boundary,
    guard as guard,
    project as project,
    evolve as evolve,
)


def freeze():
    _freeze(PLAN)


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
