"""Record AC's complete RM-20 and RM-21 paths in scratch for ac_replay.

The instrumented extension is built in a temporary directory. The one
insertion records x, p and the production kick just before each update.
The observer and all numerical/branching instructions stay in place.
"""

import argparse
import importlib.util
import json
import math
import multiprocessing as mp
import subprocess
import sysconfig
import tempfile
from collections.abc import Iterable
from hashlib import sha256
from pathlib import Path
from types import ModuleType
from typing import Any

from simtheory import rm15_core as rm
from simtheory.ac_paths import ARCHIVE, SEED, selected20  # noqa: F401
from simtheory import ac_paths
from impl import spin_ref
from simtheory import qct

INSERT = """
            if (length(args) == 11) {
                static_assert(sizeof(V) == 3 * 8 && sizeof(long) == 8);
                PyObject* out = item(args, 10);
                need(PyByteArray_CheckExact(out) && tick >= 0 && tick < 1000000);
                Py_ssize_t block = n * sizeof(V), offset = 3 * block * tick;
                need(PyByteArray_Size(out) == offset);
                if (PyByteArray_Resize(out, offset + 3*block) < 0) return nullptr;
                char* dst = PyByteArray_AsString(out) + offset;
                std::memcpy(dst, x, block);
                std::memcpy(dst + block, p, block);
                std::memcpy(dst + 2*block, kick, block);
            }
"""


def build(work: Path) -> Path:
    src = Path("experiments/rm15.cpp").read_text()
    anchor = "            if(mode==-1) return array_py(kick,n);"
    if src.count(anchor) != 1:
        raise RuntimeError("review the trace insertion for this kernel")
    cpp = work / "ac.cpp"
    cpp.write_text("#include <cstring>\n" + src.replace(anchor, INSERT + anchor))
    target = work / "_qct.so"
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-march=native",
            "-fPIC",
            "-shared",
            "-I" + sysconfig.get_path("include"),
            "-Iexperiments",
            str(cpp),
            "-lgmpxx",
            "-lgmp",
            "-o",
            str(target),
        ],
        check=True,
    )
    return target


def setup(binary: Path) -> None:
    global native
    spec = importlib.util.spec_from_file_location("_qct", binary)
    if spec is None or spec.loader is None:
        raise ImportError(binary)
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)


native: ModuleType


def record(job: tuple[Path, int, int]) -> tuple[int, int, int, int]:
    out, law, index = job
    path = out / f"{law}-{index}"
    st, code = ac_paths.start(law, index, spin_ref.draw)
    digest = rm.initial_state(st)[0]
    data = bytearray()
    args = (
        law,
        4 if law == 12 else 3,
        st.x,
        st.p,
        0 if law == 12 else -3,
        rm.WAIT,
        rm.LIMIT,
        rm.tables(),
        math.floor(2000 / qct.DT),
        code,
        data,
    )
    raw = native.run(*args)
    if law == 12:
        r = selected20()[index]
        if digest != r["start_sha256"] or tuple(int(r[k]) for k in rm.RAW[6:18]) != raw[:-2]:
            raise ArithmeticError(("archive", index, raw, r))
        frames = [raw]
    else:
        frames = list(raw)
        if frames[0][2] != frames[1][2] or frames[0][0] > frames[1][0]:
            raise ArithmeticError(("observers", index))
    final = frames[-1]
    if len(data) != final[0] * len(st.x) * 9 * 8:
        raise ArithmeticError("trace length")
    if final[2] >= 0:
        path.with_suffix(".bin").write_bytes(data)
        info: dict[str, Any] = dict(
            law=law, index=index, spin=code, digest=digest, trace=sha256(data).hexdigest(), frames=frames
        )
        path.with_suffix(".json").write_text(json.dumps(info))
    return index, code, final[2], final[0]


def batch(pool: Any, jobs: Iterable[tuple[Path, int, int]]) -> list[tuple[int, int, int, int]]:
    rows = []
    for row in pool.imap_unordered(record, jobs):
        print("index label contact stop", *row, flush=True)
        rows.append(row)
    return sorted(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        binary = build(Path(tmp))
        print("trace extension ready", flush=True)
        with mp.Pool(args.workers, setup, (binary,)) as pool:
            rows = batch(pool, [(out, 12, i) for i in selected20()])
            tasks = [(12, i) for i, _, _, _ in rows]
            groups: dict[int, list[int]] = {1: [], 3: []}
            for low in range(0, 3300, 24):
                jobs = [
                    (out, 14, i) for i in range(low, min(low + 24, 3300)) if len(groups[spin_ref.draw(SEED + i)]) < 16
                ]
                for i, code, contact, _ in batch(pool, jobs):
                    if contact >= 0 and len(groups[code]) < 16:
                        groups[code].append(i)
                if all(len(g) == 16 for g in groups.values()):
                    break
            tasks.extend((14, i) for group in groups.values() for i in group)
            if len(tasks) != 96:
                raise RuntimeError("incomplete selection")
            print("selected", tasks, flush=True)
            (out / "selected.json").write_text(json.dumps(tasks))


if __name__ == "__main__":
    main()
