"""XB-11b. Run with OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:. from repo root."""

from __future__ import annotations

import os
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import grover_slab as ka
from simtheory import walker_magnetized_plasma as old
from simtheory import stable_echo as se
from simtheory.contracts import walker_magnetized_plasma as law

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "runs/2026-12-28_stable_echo_REGISTRATION.md"
PIN = "f63bc864730e11fd269c2dca2b2251260150dea880a2fc4b775630fa4ab2f446"
GUIDES = (8, 4)
MODES = tuple(sign * k for k in (4, 8, 12, 16, 20, 24, 32, 36) for sign in (1, -1))
TONES = (0.754034, 0.965094)
CONTROLS = [("C", width) for width in (0, 3, 5)] + [("P",)]
JOBS = [(m, i) for m in GUIDES for i in (0, 1)] + CONTROLS


def freeze():
    # The control jobs live in the shared module. Check that exact source.
    pins = ((PLAN, PIN),
            (Path(old.__file__), "f96914ccfa265d5a3c8fed19cc0e61ebbce348b45688a66fbb827502e6773f0b"),
            (Path(law.__file__), "bdc201b19f613c85249e03899937a94b443d81412b5802c93834315044663e8c"))
    for path, pin in pins:
        se.check(sha256(path.read_bytes()).hexdigest() == pin, f"changed {path.name}")
    old.freeze()
    se.check(9 + 48 < 62 and ka.TONES[2:] == TONES, "guard or tones")


def illumination(index):
    # Exact old port polynomials translated along x before fields are initialized.
    return np.roll(old.patch(index), (-1, 1)[index], axis=2)


def project(s, nxt):
    """Return all signed modes at once. J belongs to the outgoing transition."""
    x = np.arange(128)
    y = (x[:, None] - x) % 128

    def transform(a, den):
        layers = ka.values(a, den)[..., y, x]
        modes = np.fft.fft(layers, axis=-1)[..., list(MODES)]
        return modes.T.copy()

    return (transform(s.e, s.den), transform(s.p, s.den), transform(s.b, s.den), transform(nxt.j, nxt.d))


def evolve(job):
    if job in CONTROLS:
        return old.evolve(job)
    m, index = job
    g = law.Grid(128, 4, m, 0, 3, True)
    s = law.start(g, illumination(index))
    mask = old.boundary(g)
    old.guard(g, s, mask)
    changes = 0
    bent = overlap = False
    samples = []
    for _ in range(48):
        nxt = law.step(g, s)
        old.guard(g, nxt, mask)
        changes += int(np.count_nonzero(nxt.links != s.links))
        bent |= bool((nxt.p[:, g.paired] + g.factor * s.p[:, g.paired]).any())
        overlap |= bool((g.paired & nxt.rho.any(-1) & nxt.p.any((0, 3))).any())
        samples.append(project(s, nxt))
        s = nxt
    samples.append(project(s, s))
    arrays = [np.stack(v) for v in zip(*samples, strict=True)]
    arrays[-1] = arrays[-1][:-1]
    balances = ka.values(np.stack(law.balances(g, s)), 16 * s.den**2)
    se.finite(*arrays, balances)
    traces = {k: tuple(v[:, i] for v in arrays) for i, k in enumerate(MODES)}
    digest = sha256()
    for value in vars(s).values():
        ka.fingerprint(digest, np.asarray(value, dtype=object))
    return s.t, changes, bent, overlap, balances, digest.hexdigest(), traces


def theta(k):
    return 2 * np.pi * k / 128


def fmt(*args):
    return " ".join(f"{v:.14g}" for v in args)


def forecast(stats):
    print("FORECAST geometry | omega bin phase_deg ray_deg continuum_deg dk_total dk_direction")
    for w in TONES:
        for k in MODES:
            print(w, k, fmt(*se.geometry(w, theta(k))))
    print("FORECAST | inverse_t omega bin Re_r Im_r R Phi Re_rc Im_rc Rc Phic |r-rc| R-Rc wrapped(Phi-Phic)")
    predictions = {}
    for m in GUIDES:
        for w in TONES:
            z = np.exp(-1j * w)
            r = {k: se.reflect(z, theta(k), 1 / m, stats) for k in MODES}
            c = {k: se.continuum(w, theta(k), 1 / m, stats) for k in MODES}
            ratio = (z + 1) / (m * (z - 1))
            print("local", m, w, "p_y/p_x", ratio, "phase", np.angle(ratio), "continuum", 2j / (m * w))
            for k in MODES:
                phi, phic = se.phase(r[k], r[-k]), se.phase(c[k], c[-k])
                predictions[m, w, k] = (r[k], phi, ratio)
                diff = se.phase(np.exp(1j * phi), np.exp(1j * phic))
                print(m, w, k, fmt(r[k].real, r[k].imag, abs(r[k])**2, phi, c[k].real, c[k].imag,
                                   abs(c[k])**2, phic, abs(r[k] - c[k]), abs(r[k])**2 - abs(c[k])**2, diff))
    print("controls VAC", old.VAC.tolist(), "cold", {k: v.tolist() for k, v in old.COLD.items()})
    print("T all eight echoes: norm>1e-10 rel<=1e-5 | E exact | N checked | A,C <=1e-5", flush=True)
    return predictions


def angles(results, predictions, stats):
    print("A | inverse_t omega bin Re_r Im_r R Phi Re_local Im_local local_phase "
          "rel_r rel_R err_Phi rel_phasor rel_local err_local_phase")
    passed = True
    for m in GUIDES:
        for w in TONES:
            estimates = {}
            for k in MODES:
                records = [results[m, i][-1][k] for i in (0, 1)]
                estimates[k] = se.synthesize(records, np.exp(-1j * w), theta(k), stats)
            for k in MODES:
                r, local = estimates[k]
                pred, phi0, ratio = predictions[m, w, k]
                phi = se.phase(r, estimates[-k][0])
                phasor = np.exp(1j * (phi - phi0))
                errors = (abs(r / pred - 1), abs(abs(r / pred)**2 - 1), abs(np.angle(phasor)),
                          abs(phasor - 1), abs(local / ratio - 1), abs(se.phase(local, ratio)))
                se.finite(errors)
                ok = abs(pred) > 1e-6 and max(errors) <= 1e-5
                print(m, w, k, fmt(r.real, r.imag, abs(r)**2, phi, local.real, local.imag, np.angle(local),
                                   *errors), "PASS" if ok else "FAIL")
                passed &= bool(ok)
    return passed


def transients(results, stats):
    print("T | inverse_t launch bin norm relative")
    passed = True
    for m in GUIDES:
        for i in (0, 1):
            for k in (16, -16):
                norm, error = se.echo(results[m, i][-1][k], theta(k), 1 / m, stats)
                ok = norm > 1e-10 and error <= 1e-5
                print(m, "AB"[i], k, fmt(norm, error), "PASS" if ok else "FAIL", flush=True)
                passed &= ok
    return passed


def controls(results):
    print("C | omega width vacuum_L vacuum_R R T rel_L rel_R rel_Rpower rel_T")
    passed = True
    for job in CONTROLS:
        steps, changes, _, _, bal, _, _ = results[job]
        pin = job[0] == "P"
        passed &= steps == (192 if pin else 512) and changes == 0 and (not pin or not bal.any())
    for i, w in enumerate(ka.TONES):
        vac = ka.lock(results["C", 0][-1], w)
        incident = np.array([ka.flux(vac, j) for j in (0, 1)])
        se.check((incident > 0).all(), "vacuum flux")
        for width in (3, 5):
            cut = ka.lock(results["C", width][-1], w)
            rt = np.array([-ka.flux(cut - vac, 0), ka.flux(cut, 1)]) / incident
            errors = abs(np.r_[incident / old.VAC[i], rt / old.COLD[width][i]] - 1)
            se.finite(errors)
            print(w, width, fmt(*incident, *rt, *errors))
            passed &= bool(max(errors) <= 1e-5)
    return passed


def run():
    freeze()
    print("XB-11b registration SHA-256", PIN, flush=True)
    se.check(os.environ.get("OPENBLAS_NUM_THREADS") == "1", "set OPENBLAS_NUM_THREADS=1")
    stats = se.Stats()
    predictions = forecast(stats)
    with ProcessPoolExecutor(max_workers=len(JOBS)) as pool:
        futures = {job: pool.submit(evolve, job) for job in JOBS}
        results = {j: f.result() for j, f in futures.items()}
    exact = True
    print("E | job ticks switches bent overlap K support field bare stagger terminal_sha256")
    for job, (n, changes, bend, overlap, amounts, digest, _) in results.items():
        print(job, n, changes, int(bend), int(overlap), fmt(*amounts), digest)
        if job not in CONTROLS:
            exact &= n == 48 and bend and overlap
    print("audited ticks", sum(row[0] for row in results.values()),
          "max integer energy residual 0 max local magnetic work 0", flush=True)
    verdicts = {"E": exact, "C": controls(results), "A": angles(results, predictions, stats),
                "T": transients(results, stats)}
    print("N | class systems max_kappa2 max_rel_residual max_abs_residual")
    for kind, (n, c, r, a) in sorted(stats.rows.items()):
        print(kind, n, fmt(c, r, a))
    verdicts["N"] = {key: row[0] for key, row in stats.rows.items()} == {
        "interface": 2112, "continuum": 64, "optical": 64, "local": 64, "slab": 2048, "vacuum": 2048
    }
    for name, ok in verdicts.items():
        print(name, "PASS" if ok else "FAIL")
    return all(verdicts.values())


def main():
    try:
        passed = run()
    except Exception as exc:
        print("XB-11b FAIL | mandatory check or execution failure", type(exc).__name__, str(exc), flush=True)
        raise
    print("XB-11b", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
