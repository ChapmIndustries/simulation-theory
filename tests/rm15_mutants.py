"""Build independent single-source mutants. Count semantic assertion failures only."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

from test_rm15 import check_products, check_sample

from simtheory import qct

OBSERVER = (
    ("early", "time>=wait", "time>=wait-1"),
    ("late", "time>=wait", "time>wait"),
    ("no reset", "since[j]=-1;continue;", "continue;"),
    ("recontact", "if(mask&near)", "if(false)"),
    ("no shell", "!(mask&shell)", "true"),
    ("rigid bonds", "cut=hi[t]*Q;", "cut=lo[t]*Q;"),
    ("loose birth", "I cut=lo[t]*Q;", "I cut=hi[t]*Q;"),
    ("capture as exchange", "bit(1,2),7", "bit(1,2),3"),
    ("omit permuted OH", "for(int j:{2,3})", "for(int j:{2})"),
    ("merge branches", "bit(2,3),5", "bit(2,3),4"),
    ("missing O2", "i!=o && j!=o", "false"),
    ("ignore identity", "add(1<<(3-j),bit(0,j)", "add(1<<(3-j),bit(0,1)"),
)
SAMPLER = (
    ("uniform radius", "sqrt(g.random())", "g.random()"),
    ("single exponential", "log(1 - g.random()) + log(1 - g.random())", "log(1 - g.random())"),
    ("half speed", "speed = sqrt", "speed = 0.5 * sqrt"),
    ("missing v factor", "sqrt(8 * KB", "sqrt(4 * KB"),
    ("no thermal velocity", "g.gauss(0, sqrt(kt / (AMU * MASS[e])))", "0.0"),
)


def load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("_qct", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    check_sample(qct)
    source = Path("experiments/rm15.cpp").read_text()
    judge = source[source.index("struct Judge") : source.index("void check(")]
    tracer = source[source.index("PyObject* trace(") : source.index("PyMethodDef qct_api")]
    extra = ""
    methods = ""
    for j, (_, before, after) in enumerate(OBSERVER):
        assert before in judge
        extra += judge.replace(before, after, 1).replace("Judge", f"Mutant{j}")
        extra += tracer.replace("Judge", f"Mutant{j}").replace("trace(", f"trial{j}(")
        methods += f'{{"trial{j}",trial{j},METH_VARARGS,nullptr}},'
    marker = "PyMethodDef qct_api[]={"
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "mutant.cpp"
        path.write_text(source.replace(marker, extra + marker + methods))
        lib = Path(d) / "_qct.so"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O0",
                "-shared",
                "-fPIC",
                "-Iexperiments",
                "-I" + sysconfig.get_path("include"),
                str(path),
                "-lgmpxx",
                "-lgmp",
                "-o",
                str(lib),
            ],
            check=True,
        )
        native = load(lib)
        check_products(native.trace)
        for j, (name, _, _) in enumerate(OBSERVER):
            try:
                check_products(getattr(native, f"trial{j}"))
            except AssertionError as err:
                print("KILL", name, err)
            else:
                raise AssertionError(f"survivor {name}")
    raw = Path("src/simtheory/qct.py").read_text()
    for name, before, after in SAMPLER:
        assert before in raw
        mod = ModuleType("trial")
        exec(compile(raw.replace(before, after, 1), "trial", "exec"), mod.__dict__)
        try:
            check_sample(mod)
        except AssertionError as err:
            print("KILL", name, err)
        else:
            raise AssertionError(f"survivor {name}")
    print("killed", len(OBSERVER) + len(SAMPLER))


# Each row changes one rule and exercises the actual Python law. The
# independently compiled unmutated native law is the impulse oracle.
SADDLE = (
    ("O height", "_surface", "_at(591000)", "_at(590000)"),
    ("OH height", "_surface", "_at(243706)", "_at(244706)"),
    ("O HH", "_surface", "_at(890076)", "_at(741440)"),
    ("O forming", "_surface", "_at(1217637)", "_at(1250000)"),
    ("OH HH", "_surface", "_at(829000)", "_at(741440)"),
    ("OH forming", "_surface", "_at(1329000)", "_at(1290000)"),
    ("trans", "_surface", "+ 297993079 * j", "- 297993079 * j"),
    ("spectator tilt", "_surface", "123601477", "250380004"),
    ("spectator stretch", "_surface", "_at(968000)", "_at(969660)"),
    ("axes", "_surface", "60 * dy", "-60 * dy"),
    ("water curvature", "_surface", "- 4 * _mul(dy, dy)", "+ 4 * _mul(dy, dy)"),
    ("unit scale", "_unit", "b.Q**2 * U", "b.Q * U"),
    ("no OO screen", "_patch_star", "_fall(r, 160, 200)", "0"),
    ("short taper", "_patch_star", "_fall(x, 101, 131)", "_fall(x, 101, 120)"),
    ("no pressure", "_pressure", "5 * active", "0 * active"),
    ("no stretch", "_strain", "35 * (S - b.taper", "0 * (S - b.taper"),
    ("compression", "_strain", "r, 74, 96", "r, 74, 89"),
    ("angular cost", "_Stencil8", "angle = nearest(angle, 2)", "angle = nearest(angle, 1)"),
    ("reverse kick", "patch_forces", "diff -= sign * _patch_star", "diff += sign * _patch_star"),
)


def saddle() -> None:
    import inspect

    from test_reactive_md_transfer import _FRAMES, test_saddle_native, test_saddle_targets

    from simtheory.contracts.reactive_md import coordination, transfer

    def check() -> None:
        test_saddle_targets()
        for case, transition in _FRAMES:
            test_saddle_native(case, transition)

    if not __debug__:
        raise RuntimeError("assertions required")
    check()
    for name, attr, before, after in SADDLE:
        module = coordination if attr in ("_strain", "_pressure", "_Stencil8") else transfer
        raw = inspect.getsource(getattr(module, attr))
        assert raw.count(before) == 1, name
        ns = dict(vars(module))
        exec(compile(raw.replace(before, after), name, "exec"), ns)
        with patch.object(module, attr, ns[attr]):
            try:
                check()
            except AssertionError as err:
                print("KILL", name, err)
            else:
                raise AssertionError(f"survivor {name}")
    print("killed on TRANSFER_SADDLE", len(SADDLE))


if __name__ == "__main__":
    if sys.argv[1:] == ["--saddle"]:
        saddle()
    else:
        main()
