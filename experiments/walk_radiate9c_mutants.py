"""Single faults in a private copy of the observer, on a short genuine XB-9c prefix."""

from dataclasses import replace
from pathlib import Path
from types import ModuleType


from experiments import walk_radiate9c as hb
from simtheory.contracts.walk_waves import require

# Label, expected failed audit, original expression, replacement.
FAULTS = (
    ("reverse-current", "reference", "law.dual(new_b) - j", "law.dual(new_b) + j"),
    ("stale-b", "reference", "law.dual(new_b) - j", "law.dual(b) - j"),
    ("reverse-curl", "reference", "b - 0.25 * law.curl(e)", "b + 0.25 * law.curl(e)"),
    ("quadratic-current", "reference", "j = factor * crossings", "j = factor**2 * crossings"),
    ("drop-background", "split", "factor * source_charge", "factor * (source_charge + initial_density)"),
    ("backward-gradient", "split", "np.roll(phi, -1, i)", "np.roll(phi, 1, i)"),
    ("wrong-Laplacian", "split", "k = 4 * np.sin", "k = 2 * np.sin"),
    ("keep-harmonic", "split", "e - longitudinal - harmonic", "e - longitudinal"),
    ("leave-longitudinal", "split", "e - longitudinal - harmonic", "e - harmonic"),
    ("raw-work", "balance", "work(mid, jt)", "work(mid, j)"),
    ("drop-shadow", "balance", "- b * law.curl(e) / 2", "- 0 * law.curl(e) / 2"),
    ("wrong-current-projection", "ampere", "se[1], sj[1]", "se[1], sj[0]"),
    ("skip-east", "balance", "[1, -1, -1, 1]", "[0, -1, -1, 1]"),
    ("reverse-north", "balance", "[1, -1, -1, 1]", "[1, 1, -1, 1]"),
    ("skip-west", "balance", "[1, -1, -1, 1]", "[1, -1, 0, 1]"),
    ("reverse-south", "balance", "[1, -1, -1, 1]", "[1, -1, -1, -1]"),
    ("east-inner-only", "balance", "b[lo:hi, hi - 1] + b[lo:hi, hi]", "2 * b[lo:hi, hi - 1]"),
    ("offset-north", "balance", "x[hi, lo:hi]", "x[hi, lo+1:hi+1]"),
    ("unstagger-E", "balance", "contour(mid, b, r)", "contour(trans, b, r)"),
    ("lag-b", "balance", "contour(mid, b, r)", "contour(mid, self.b, r)"),
    ("clip-inflow", "balance", "(rim(m, r) * shared).sum(axis=1)", "abs(rim(m, r) * shared).sum(axis=1)"),
)


def probe(record, change=None):
    path = Path(hb.__file__)
    code = path.read_text(encoding="utf-8")
    if change:
        before, after = change
        require(code.count(before) == 1, "ambiguous fault")
        code = code.replace(before, after)
    module = ModuleType("_hb_probe")
    module.__file__ = str(path)
    exec(compile(code, str(path), "exec"), module.__dict__)
    module.SIZE = 32
    module.RADII = (2, 4)
    module.initial_density = hb.embed(record[0].rho, record[0].d)
    load = module.Load(3)
    for s in record[1:]:
        args = [hb.embed(v, s.d) for v in (s.j, s.rho + s.beta, s.e, s.b)]
        load.advance(s.t, *args)
    return load.errors


def run():
    hb.freeze()
    record = list(hb.trajectory(6))
    clean = probe(record)
    require(all(x <= hb.TOL for x in clean.values()), "bad control")
    print("control=PASS ticks=1..6 m=16 q=3 box=32 R=2,4")
    killed = 0
    for name, audit, before, after in FAULTS:
        errors = probe(record, (before, after))
        good = clean[audit] <= hb.TOL < errors[audit]
        print(f"{'KILL' if good else 'SURVIVE'} {name} {audit}={errors[audit]:.6e}")
        killed += int(good)

    a, b = record[:2]
    hb.ledger(a, b, a.k)
    broken = (
        ("floating-beta", "pinned charge", replace(b, beta=-b.rho)),
        ("reverse-support", "loaded support work", replace(b, support=-b.support)),
        ("erase-field", "loaded field work", replace(b, field=0 * b.field)),
        ("shift-K", "constant K", replace(b, k=b.k + 1)),
    )
    for name, audit, child in broken:
        try:
            hb.ledger(a, child, a.k)
        except ValueError as exc:
            if str(exc) != audit:
                raise
            print(f"KILL {name} {audit}")
            killed += 1
        else:
            print(f"SURVIVE {name}")
    count = len(FAULTS) + len(broken)
    print(f"XB-9c mutants killed={killed}/{count}")
    require(killed == count and count >= 12, "mutant survived")
    return killed


if __name__ == "__main__":
    run()
