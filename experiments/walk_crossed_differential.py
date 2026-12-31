"""FB. Run from the repository root with PYTHONPATH=src:. and -m experiments.walk_crossed_differential."""

from dataclasses import dataclass

from impl import walk_crossed_ref as ref
from simtheory.experiment_workers import worker_pool
from simtheory.walk_crossed_differential import (
    ROOT as ROOT,
    PINS as PINS,
    Delta as Delta,
    compare as compare,
    production as production,
    verify as _verify,
)


def verify():
    _verify(ref)


@dataclass
class Counts:
    launches: int = 0
    transitions: int = 0
    compared: int = 0
    bad_launches: int = 0
    bad_transitions: int = 0
    unequal: int = 0
    first: str = ""

    def record(self, t, diff):
        if t != self.launches + self.transitions:
            raise ValueError("nonconsecutive slice")
        self.compared += diff.compared
        self.unequal += diff.unequal
        if t:
            self.transitions += 1
            self.bad_transitions += int(diff.unequal != 0)
        else:
            self.launches += 1
            self.bad_launches += int(diff.unequal != 0)
        if diff.unequal and not self.first:
            self.first = f"t={t} {diff.first}"


def run_case(case):
    verify()
    prod = production(case)
    states = {g: ref.launch(case, g) for g in "AB"}
    counts = {g: Counts() for g in "AB"}
    paired = gauge_errors = 0
    first_gauge = None
    for t in range(6 * case.w + 1):
        for g in "AB":
            walk, array = prod[g]
            if t:
                states[g] = ref.step(case, g, t - 1, states[g])
                array = walk.step(array, t - 1)
                prod[g] = walk, array
            counts[g].record(t, compare(case.L, states[g], array))
        paired += 1
        if ref.reframe(case, states["A"]) != states["B"]:
            gauge_errors += 1
            if first_gauge is None:
                first_gauge = t
    return case, counts, paired, gauge_errors, first_gauge


def report(results):
    if tuple(item[0] for item in results) != ref.CASES:
        raise ValueError("incomplete or out-of-order case table")
    rows = []
    pairs = errors = 0
    for i, (case, counts, paired, bad, first) in enumerate(results, 1):
        end = 6 * case.w
        if set(counts) != {"A", "B"} or paired != end + 1:
            raise ValueError("missing gauge or slice")
        pairs += paired
        errors += bad
        print(f"case={i} L={case.L} e={case.e} b={case.b} pairs={paired} gauge_diffs={bad}")
        if bad:
            print(f"  first gauge difference t={first}")
        for g in "AB":
            r = counts[g]
            if (r.launches, r.transitions, r.compared) != (1, end, (end + 1) * case.L**2 * 4 * 128):
                raise ValueError("incomplete gauge history")
            rows.append(r)
            print(
                f"  {g} t=0..{end} hops={r.transitions} coeffs={r.compared} "
                f"bad_launches={r.bad_launches} bad_hops={r.bad_transitions} diffs={r.unequal}"
            )
            if r.first:
                print(f"  first {r.first}")
    launches = sum(r.launches for r in rows)
    hops = sum(r.transitions for r in rows)
    coeffs = sum(r.compared for r in rows)
    if (launches, hops, coeffs, pairs) != (18, 2352, 576454656, 1185):
        raise ValueError("coverage differs from FB registration")
    bad0 = sum(r.bad_launches for r in rows)
    bad1 = sum(r.bad_transitions for r in rows)
    diffs = sum(r.unequal for r in rows)
    ok = not (diffs or errors or bad0 or bad1)
    print(
        f"launches={launches} transitions={hops} slices={launches + hops} "
        f"polynomials={coeffs // 128} coefficients={coeffs} gauge_pairs={pairs}"
    )
    print(
        f"bad_launches={bad0} bad_transitions={bad1} bad_slices={bad0 + bad1} "
        f"coefficient_diffs={diffs} gauge_diffs={errors}"
    )
    print("FB differential", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    verify()
    for path, digest in PINS.items():
        print(f"verified {digest}  {path}")
    # Start the largest grids first, emit results in registration order.
    order = sorted(ref.CASES, key=lambda c: -c.L)
    with worker_pool(4, limit=len(order)) as pool:
        results = dict(zip(order, pool.map(run_case, order), strict=True))
    return report([results[c] for c in ref.CASES])


if __name__ == "__main__":
    raise SystemExit(main())
