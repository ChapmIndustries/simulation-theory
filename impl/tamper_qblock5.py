#!/usr/bin/env python3
"""Tamper every value of the chain-5 golden file and list what the Go verifier still accepts.

Each scalar is changed once (integers +1, booleans flipped, hex strings changed at the
start, middle and end, other strings suffixed), the Go verifier is run on the result,
and every mutation it still accepts is reported, grouped by field. A mutated reject
record that is still rejected with the same code is a correct survivor; everything
else in the list is a field the verifier does not yet recompute.

Usage: python impl/tamper_qblock5.py   (needs Go; run from the repo root)
"""

from __future__ import annotations

import collections
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from collections.abc import Iterator

ROOT = Path(__file__).resolve().parents[1]
GO_DIR = ROOT / "impl" / "go" / "qblock5"
GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain5_golden.json"
METADATA = {"note", "contract", "name"}
HEX = set("0123456789abcdef")


def walk(obj: Any, path: list[Any]) -> Iterator[tuple[list[Any], Any]]:
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, path + [k])
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, path + [i])
    else:
        yield path, obj


def mutations(value: Any) -> list[Any]:
    if isinstance(value, bool):
        return [not value]
    if isinstance(value, int):
        return [value + 1 if value < 2**64 - 1 else value - 1]
    if isinstance(value, str) and value and set(value) <= HEX:
        out = []
        for pos in sorted({0, len(value) // 2, len(value) - 1}):
            chars = list(value)
            chars[pos] = "1" if chars[pos] != "1" else "2"
            out.append("".join(chars))
        return out
    if isinstance(value, str):
        return [value + "x"]
    return []


def main() -> int:
    binary = Path(tempfile.mkdtemp()) / "qb5"
    subprocess.run(["go", "build", "-o", str(binary), "."], cwd=GO_DIR, check=True)
    golden = json.loads(GOLDEN.read_text())
    tmp = binary.parent / "tampered.json"

    def accepts(doc: Any) -> bool:
        tmp.write_text(json.dumps(doc))
        return subprocess.run([str(binary), "verify", str(tmp)], capture_output=True).returncode == 0

    if not accepts(golden):
        print("original golden file rejected")
        return 1
    total = 0
    survivors: collections.Counter[str] = collections.Counter()
    for path, value in list(walk(golden, [])):
        if path[-1] in METADATA:
            continue
        for new in mutations(value):
            doc = copy.deepcopy(golden)
            target = doc
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = new
            total += 1
            if accepts(doc):
                survivors[".".join(str(p) for p in path if not isinstance(p, int))] += 1
    print(f"mutations {total} survivors {sum(survivors.values())}")
    for field, count in sorted(survivors.items()):
        print(f"  {count:4d}  {field}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
