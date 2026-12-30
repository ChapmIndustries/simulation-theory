"""FB sensitivity. Each trial changes one expression in the frozen reference only."""

import sys
from functools import partial
from hashlib import sha256
from pathlib import Path
from types import ModuleType

from impl import walk_crossed_ref as ref
from simtheory import walk_crossed_differential as diff
from simtheory.experiment_workers import worker_pool

# label, 1-based table row, gauge, last included tick, from, to
EDITS = (
    ("ceiling", 1, "A", 0, "* (n - 3)**r2) // n**r2", "* (n - 3)**r2 + n**r2 - 1) // n**r2"),
    ("drop-packet-phase", 1, "A", 0, "k = (case.b * x * y) // 2", "k = 0"),
    ("negative-field-chirality", 4, "A", 0, "(1 if case.b > 0 else -1)", "1"),
    ("L32-slope", 5, "A", 0, "(187, 952", "(274, 952"),
    ("L32-level", 5, "B", 0, "859, 513", "859, 512"),
    ("reverse-shift-phase", 1, "A", 0, "-link(case,", "link(case,"),
    ("add-shift", 6, "A", 0, "sub, local, incoming", "add, local, incoming"),
    ("double-delta", 9, "B", 0, "_monomial(1, 0, 0)", "_monomial(2, 0, 0)"),
    ("wrong-frame-sign", 1, "B", 0, "phase(p, -case.b", "phase(p, case.b"),
    ("lose-half-turn-sign", 1, "A", 1, "if blocks % 2:", "if False:"),
    ("unsigned-wrap", 1, "B", 1, "tuple(map(neg, p[cut:]))", "p[cut:]"),
    ("identity-coin", 1, "A", 1, "enumerate(reflect(state[r]))", "enumerate(state[r])"),
    ("east-coin-sign", 1, "B", 1, "sub, vertical, ew", "add, vertical, ew"),
    ("wrong-pair", 7, "A", 1, "sub, n, s", "sub, e, s"),
    ("keep-slot", 8, "A", 1, "slot = (d + 2) % 4", "slot = d"),
    ("reverse-Y", 1, "A", 1, "dest = case.move(r, d)", "dest = case.move(r, (-d) % 4)"),
    (
        "silence-east-seam",
        1,
        "A",
        1,
        "= phase(outgoing, k)",
        "= ZERO if d == 0 and dest[0] < r[0] else phase(outgoing, k)",
    ),
    ("negative-edge", 1, "B", 2, "value if forward else -value", "value if forward or t else -value"),
    ("field-A-sign", 1, "A", 2, "(electric, case.b * x)", "(electric, (-1 if t else 1) * case.b * x)"),
    ("field-B-sign", 1, "B", 1, "electric - case.b * y", "electric + case.b * y"),
    ("advanced-clock", 1, "A", 1, "gauge, t, r, d)", "gauge, t + 1, r, d)"),
    ("electric-off", 8, "B", 3, "electric = -case.e * t", "electric = 0"),
    ("electric-sign", 3, "A", 2, "electric = -case.e", "electric = case.e"),
    ("last-kick", 2, "B", 120, "electric = -case.e * t", "electric = -case.e * (t % 119)"),
)


def variant(source, name, old, new):
    if source.count(old) != 1 or old == new:
        raise ValueError(f"nonunique or null edit {name}")
    changed = source.replace(old, new)
    module = ModuleType("_fb_" + name.replace("-", "_"))
    sys.modules[module.__name__] = module
    try:
        exec(compile(changed, f"<FB {name}>", "exec"), module.__dict__)
    finally:
        del sys.modules[module.__name__]
    return module, sha256(changed.encode("utf-8")).hexdigest()


def probe(module, row, gauge, end):
    """Return only a real value difference. A malformed slice or exception aborts."""
    case = module.CASES[row - 1]
    base = ref.CASES[row - 1]
    if (case.L, case.e, case.b, case.w) != (base.L, base.e, base.b, base.w) or not 0 <= end <= 6 * base.w:
        raise ValueError("invalid prefix")
    walk, array = diff.production(base)[gauge]
    state = module.launch(case, gauge)
    for t in range(end + 1):
        if t:
            state = module.step(case, gauge, t - 1, state)
            array = walk.step(array, t - 1)
        delta = diff.compare(base.L, state, array)
        if delta.unequal:
            return f"t={t} diffs={delta.unequal} {delta.first}"
    return None


def evaluate(source, edit):
    name, row, gauge, end, old, new = edit
    clean = probe(ref, row, gauge, end)
    if clean is not None:
        raise RuntimeError(f"unclean baseline {name} {clean}")
    module, digest = variant(source, name, old, new)
    return digest, probe(module, row, gauge, end)


def main():
    diff.verify(ref)
    source = Path(ref.__file__).read_bytes().decode("utf-8")
    hashes = set()
    killed = 0
    with worker_pool(1, limit=len(EDITS)) as pool:
        results = pool.map(partial(evaluate, source), EDITS)
        for (name, row, gauge, end, *_), (digest, result) in zip(EDITS, results, strict=True):
            if digest in hashes:
                raise ValueError("repeated mutant")
            hashes.add(digest)
            killed += int(result is not None)
            print(
                "KILL" if result else "SURVIVE",
                name,
                f"clean=0..{end} case={row}{gauge}",
                result or "no difference",
                f"sha256={digest}",
            )
    passed = killed == len(EDITS) and killed >= 12
    print(
        f"FB reference mutants clean={len(EDITS)} killed={killed}/{len(EDITS)} "
        f"survived={len(EDITS) - killed} errors=0",
        "PASS" if passed else "FAIL",
    )
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
