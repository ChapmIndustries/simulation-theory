"""WE-AB-2 optional layout audit. Enumerate ordered chains on local fake targets."""
import os
from fractions import Fraction
from itertools import pairwise

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "RAYON_NUM_THREADS",
            "MKL_NUM_THREADS", "QISKIT_NUM_PROCS"):
    os.environ[key] = "1"
os.environ["QISKIT_PARALLEL"] = "FALSE"

from qiskit_ibm_runtime.fake_provider import FakeFez, FakeKingston, FakeTorino  # noqa: E402

WEIGHTS = (5, 2, 2, 2, 1)
PLANS = (
    (FakeFez, (141, 142, 143, 136, 123, 124)),
    (FakeKingston, (152, 151, 150, 149, 148, 147)),
    (FakeTorino, (36, 29, 28, 27, 17, 8)),
)


def chains(neighbors, path=()):
    if len(path) == 6:
        yield path
        return
    for q in neighbors[path[-1]] if path else neighbors:
        if q not in path:
            yield from chains(neighbors, path + (q,))


def audit(backend, declared):
    target = backend.target
    readout = {q: prop.error for (q,), prop in target["measure"].items()}
    cz = {edge: prop.error for edge, prop in target["cz"].items()}
    graph = {q: [] for q in readout}
    for u, v in cz:
        if (v, u) in cz and u in graph and v in graph:
            graph[u].append(v)
    # Both orientations can occur on a physical edge. Avoid silently picking
    # one if a future calibration gives the two directions different costs.
    if any(cz[u, v] != cz[v, u] for u in graph for v in graph[u]):
        raise ValueError("asymmetric CZ errors require a directional convention")

    def rank(convert):
        m = {q: convert(err) for q, err in readout.items()}
        c = {edge: convert(err) for edge, err in cz.items()}

        def score(path):
            return sum(m[q] for q in path) + sum(
                w * c[e] for w, e in zip(WEIGHTS, pairwise(path), strict=True)
            )
        return sorted((score(path), path) for path in chains(graph))

    # Exact sums over stored binary values isolate accumulation roundoff.
    # Also test shortest decimal representations and ordinary grouped sums.
    exact = rank(Fraction)
    decimal = rank(lambda x: Fraction(str(x)))
    floating = rank(float)

    def winners(rows):
        return [p for cost, p in rows if cost == rows[0][0]]

    best, chosen = exact[0]
    tied = winners(exact)
    gap = next((value - best for value, _ in exact if value > best), None)
    actual = dict((p, value) for value, p in exact).get(declared)
    print(backend.name, "chains", len(exact), "symmetric_CZ", True,
          "best", chosen, "cost", format(float(best), ".17g"),
          "ties_excluding_best", tied[1:],
          "gap_to_next_distinct", None if gap is None else format(float(gap), ".12g"))
    print("  declared", declared, "matches", chosen == declared,
          "declared_excess", None if actual is None else float(actual - best),
          "decimal_and_float_agree_on_winners", winners(decimal) == tied == winners(floating))
    if winners(decimal) != tied or winners(floating) != tied:
        print("  decimal_winners", winners(decimal), "float_winners", winners(floating))
    return chosen == declared


if __name__ == "__main__":
    results = [audit(cls(), layout) for cls, layout in PLANS]
    raise SystemExit(0 if all(results) else 1)
