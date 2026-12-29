"""Single-site PC mutants. Only a wrong output kills a mutant, never a crash."""

from pathlib import Path
from types import ModuleType

import pytest

from simtheory import reactive_fast
from simtheory.contracts import reactive_bend as m

Q = m.Q
CHANGES = (
    ("minimum image", "(u-x+half) % box - half", "u-x"),
    ("OO valence", "return v, a, 2*w", "return v, a, w"),
    ("oxygen allowance", "[-el*S for el", "[0*el for el"),
    ("screen attenuation", "f = S - (onset*", "f = S - (0*onset*"),
    ("screen response", "self.raw[hh], e, row[2]", "self.raw[hh], e, self.raw[e][2]"),
    ("one oxygen only", "in self.triangles[e]:", "in self.triangles[e][:1]:"),
    ("O to H orientation", "if reverse else d", "if False else d"),
    ("angle count", "self.energy += m.angle", "self.energy += 2*m.angle"),
    ("transverse", "if not q and kind != 1:", "if not q:"),
    ("angle response", "angle += m.angle", "angle += 0*m.angle"),
    ("stale adjacent order", "touched.update(self.incident[node])", "touched.update(())"),
    ("stencil square", "square+2*q+1", "square+2*q"),
    ("incidence sign", "kick[j][axis] -= low-high", "kick[j][axis] += low-high"),
    ("energy tally", "self.energy += self.base[e]", "self.energy -= self.base[e]"),
    ("bond threshold", "order > S//2", "order > S//4"),
    ("inverse kick", "forces(previous).kick, -1", "forces(previous).kick, 1"),
)


def witnesses():
    for elements, points in [
        ("OHH", [(0, 0), (97, 0), (0, 97)]),
        ("HOH", [(0, 0), (60, 70), (120, 0)]),
        ("OHHH", [(0, 0), (146, 0), (90, 120), (100, 210)]),
        ("HHOO", [(0, 0), (140, 0), (65, 127), (67, -117)]),
        ("OOH", [(0, 0), (150, 10), (-105, 15)]),
        ("HHH", [(-94, 0), (0, 0), (94, 0)]),
        ("OOOO", [(-10, 0), (165, 0), (340, 0), (515, 0)]),
        ("HHHH", [(0, 0), (80, 10), (216, 10), (340, 20)]),
        ("HOH", [(-98, -13), (0, 0), (34, 94)]),
        ("HHHH", [(0, 0), (79, 0), (0, 79), (79, 79)]),
    ]:
        sp = tuple(int(c == "O") for c in elements)
        box = 35*Q
        x = tuple((m.nearest(a*Q, 100) % box, m.nearest(b*Q, 100) % box, 0) for a, b in points)
        yield m.State(box, sp, x, (m.ZERO,)*len(x))


def mismatch(module: ModuleType) -> str:
    for i, s in enumerate(witnesses()):
        f, g = s.forces(), module.forces(s)
        for name in ("potential", "kick", "bonds"):
            if getattr(f, name) != getattr(g, name):
                return f"case {i} {name}"
        if module.step(s).root() != s.step().root():
            return f"case {i} root"
        if module.unstep(s.step()).root() != s.root():
            return f"case {i} inverse"
    return ""


def test_clean_control():
    assert mismatch(reactive_fast) == ""


@pytest.mark.parametrize("name,old,new", CHANGES, ids=[row[0] for row in CHANGES])
def test_mutant(name, old, new):
    source = Path(reactive_fast.__file__).read_text(encoding="utf8")
    assert source.count(old) == 1
    module = ModuleType("isolated_mutant")
    exec(compile(source.replace(old, new), "<mutant>", "exec"), vars(module))
    evidence = mismatch(module)
    assert evidence, name
    print(f"{name} killed by {evidence}")
