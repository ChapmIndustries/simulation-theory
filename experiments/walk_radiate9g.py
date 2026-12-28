"""Reproduce LD on the registered base. See the run note for the command order."""

import argparse
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np

from simtheory import far_receiver as receiver
from simtheory import far_spectrum as sp
from simtheory.local_radiation import require


def lock(traces, m, r):
    """Apply the causal tone to fields, then lock in a matched retarded window.

    Contract the time weights into the tone matrix first. This is the same
    linear operator on each edge. All products of two fields come later.
    """
    ticks = sp.window(m, r)
    require(len(traces) >= ticks[-1], "partial window")
    h = np.array([float(sp.tone(m, lag)) for lag in range(ticks[-1])])
    weight = np.sin(np.pi*np.arange(len(ticks))/len(ticks))**8
    coeff = np.zeros(ticks[-1], dtype=complex)
    for t, w in zip(ticks, weight, strict=True):
        coeff[:t] += (2*w/weight.sum())*np.exp(1j*sp.omega(m)*t)*h[t-1::-1]
    x = traces[:len(coeff)].reshape(len(coeff), -1)
    return ((coeff.real @ x) + 1j*(coeff.imag @ x)).reshape(traces.shape[1:])


def good(actual, reference, limit=1e-3):
    return (np.isfinite(actual) and np.isfinite(reference) and actual > 0 and reference > 0
            and abs(actual-reference) <= limit*reference)


def small(value, limit):
    return np.isfinite(value) and 0 <= value <= limit


def score(prediction, digest, paths, obs_digests):
    sp.freeze()
    require(sha256(prediction.read_bytes()).hexdigest() == digest, "forecast digest")
    issues = []

    def check(ok, label):
        if not ok:
            issues.append(label)

    print("registration", sp.PIN, "forecast", digest)
    print("power order", *sp.LABELS)
    counts = [0, 0, 0]
    with np.load(prediction, allow_pickle=False) as expected:
        require(str(expected["pin"]) == sp.PIN, "forecast registration")
        for key, path, obs_hash in zip("PW", paths, obs_digests, strict=True):
            require(sha256(path.read_bytes()).hexdigest() == obs_hash, "trace digest")
            print(key, "observations", obs_hash)
            with np.load(path, allow_pickle=False) as data:
                require(str(data["key"]) == key and str(data["pin"]) == sp.PIN
                        and str(data["digest"]) == digest, "trace metadata")
                traces = {r: data[str(r)] for r in sp.CUTS}
                for r, arr in traces.items():
                    require(arr.shape == (sp.END, 2, 4, 2*r) and np.isfinite(arr).all(), "trace shape")
                if key == "W":
                    print("9f replication", sp.vec(data["fluence"]))
                    for r, f, v in zip(sp.CUTS, data["fluence"], sp.REFERENCE, strict=True):
                        check(good(f, v, 1e-8), f"9f {r}")
                for m in sp.MODES:
                    name = f"{key}{m}"
                    drive, drift = expected[name][:2]
                    check(small(drift, 1e-10) and drive > 0 and np.isfinite(drive), name+" input")
                    totals = {}
                    for r in sp.CUTS:
                        label = f"{name}_{r}"
                        fields = lock(traces[r], m, r)
                        model = expected[label]
                        predicted, measured = sp.powers(model), sp.powers(fields)
                        coarse = expected[label+"_coarse"]
                        for i, title in enumerate(sp.LABELS):
                            check(good(coarse[i], predicted[i], 1e-7), f"{label} quad {title}")
                            check(good(measured[i], predicted[i]), f"{label} power {title}")
                            counts[0] += 1
                        if key == "P":
                            check(good(predicted[0], sp.elliptic(sp.omega(m)), 1e-7), label+" law")
                        diffs = [sp.rel(actual, ref) for actual, ref in zip(fields, model, strict=True)]
                        for field, err in zip("MB", diffs, strict=True):
                            check(small(err, 1e-3), f"{label} field {field}")
                            counts[1] += 1
                        totals[r] = measured[0]
                        print(label, "measured", sp.vec(measured), "P/L", measured[0]/drive,
                              "rel_max", max(abs(measured/predicted - 1)), "rel_MB", *diffs)
                    for a, b in combinations(sp.CUTS, 2):
                        check(good(totals[b], totals[a]), f"{name} radius {a} {b}")
                        counts[2] += 1
                    print(name, "max radial", max(abs(totals[b]/totals[a]-1)
                                                  for a, b in combinations(sp.CUTS, 2)))
    require(counts == [324, 72, 36], "incomplete grid")
    print("power, field, radial", *counts)
    for issue in issues:
        print("MISS", issue)
    print("FAIL" if issues else "PASS", "misses", len(issues))
    return int(bool(issues))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="action", required=True)
    pre = subs.add_parser("forecast")
    pre.add_argument("source", type=Path)
    pre.add_argument("prediction", type=Path)
    sim = subs.add_parser("measure")
    sim.add_argument("key", choices=["P", "W"])
    sim.add_argument("source", type=Path)
    sim.add_argument("lib", type=Path)
    sim.add_argument("prediction", type=Path)
    sim.add_argument("digest")
    sim.add_argument("output", type=Path)
    end = subs.add_parser("score")
    end.add_argument("prediction", type=Path)
    end.add_argument("digest")
    end.add_argument("paths", type=Path, nargs=2)
    end.add_argument("obs_digests", nargs=2)
    a = p.parse_args()
    if a.action == "forecast":
        sp.forecast(a.source, a.prediction)
    elif a.action == "measure":
        receiver.measure(a.key, a.source, a.lib, a.prediction, a.digest, a.output)
    else:
        return score(a.prediction, a.digest, a.paths, a.obs_digests)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
