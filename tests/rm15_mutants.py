"""Build independent single-source mutants. Count semantic assertion failures only."""

from __future__ import annotations

import importlib.util
import subprocess
import sysconfig
import tempfile
from pathlib import Path
from types import ModuleType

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


if __name__ == "__main__":
    main()
