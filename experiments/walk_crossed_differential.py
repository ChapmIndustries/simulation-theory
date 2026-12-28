"""FB. Run from the repository root with PYTHONPATH=src:. and -m experiments.walk_crossed_differential."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np

from experiments import walk_crossed8 as original
from impl import walk_crossed_ref as ref
from simtheory.contracts import walk_crossed as law
from simtheory.experiment_workers import worker_pool

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "runs/2026-12-27_FB_cleanroom_REGISTRATION.md": "d1678a86ff495141faa5a477dd8bb8bbdebf1e103163c40b3d17cd72ba162799",
    "impl/walk_crossed_ref.py": "82edee0a66d6aa60f156025ed07558bf44f99a6ee25ef21e788f92a4f66dd3e3",
    "runs/2026-12-27_walk_crossed8_REGISTRATION.md": "eaf6f44c8177d5f5db7c05c57292d96006c49522c2c323bae30ef8d255e228b4",
    "src/simtheory/contracts/walk_crossed.py": "5a215de67c02f72b3d664a9ab1b2aa7d80323b2435ef29e520df6b5b35fcc827",
    "experiments/walk_crossed8.py": "77f4062d7ef3e9ff8df0c9185b88abe8c2cbab04871ae7cbd9b72dea51a41e0a",
}


def verify():
    for name, digest in PINS.items():
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"pin mismatch {name}")
    for module, path in (
        (ref, "impl/walk_crossed_ref.py"),
        (law, "src/simtheory/contracts/walk_crossed.py"),
        (original, "experiments/walk_crossed8.py"),
    ):
        if Path(module.__file__).resolve() != ROOT / path:
            raise ValueError(f"unexpected module {path}")
    original.freeze()
    if tuple((c.L, c.e, c.b) for c in ref.CASES) != original.CASES or len(set(ref.CASES)) != 9:
        raise ValueError("case table changed")


@dataclass(frozen=True)
class Delta:
    compared: int
    unequal: int
    first: str = ""


def compare(n, state, array):
    """Visit each (Y,X,slot,k) exactly once. Count *all* bad entries on a bad slice."""
    if type(array) is not np.ndarray or array.dtype != object or array.shape != (4, n, n, 128):
        raise ValueError("production layout")
    if type(state) is not dict or len(state) != n * n:
        raise ValueError("reference layout")
    compared = unequal = 0
    first = ""
    for row in range(n):
        y = row - n // 2
        for col in range(n):
            x = col - n // 2
            cell = state[x, y]
            if type(cell) is not tuple or len(cell) != 4:
                raise ValueError("channel count")
            for d, a in enumerate(cell):
                b = tuple(array[d, row, col].tolist())
                if type(a) is not tuple or len(a) != 128:
                    raise ValueError("power count")
                if set(map(type, a)) != {int} or set(map(type, b)) != {int}:
                    raise TypeError("expected unbounded Python integers")
                compared += len(a)
                if a != b:
                    for k, (u, v) in enumerate(zip(a, b, strict=True)):
                        if u != v:
                            unequal += 1
                            if not first:
                                first = f"X={x} Y={y} slot={'ENWS'[d]} k={k} ref={u} prod={v}"
    return Delta(compared, unequal, first)


def production(case):
    """The original runner creates B by applying the production frame at launch only."""
    wa, wb = (law.Crossed(case.L, case.e, case.b, g) for g in (0, 1))
    a = original.launch(wa)
    return {"A": (wa, a), "B": (wb, wa.frame()(a))}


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
