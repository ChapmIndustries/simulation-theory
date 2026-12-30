"""RM-22 regression checks against every historical bath request.

Run from repo root with PYTHONPATH set to each version of src in turn:
    python tests/test_rm22_legacy.py CHECKPOINT OUT.bin
Compare OUT.bin with cmp. Includes RM-14 beyond its 8192-phase scoring cut
through the nominal 16384 horizon. RM-16 box replays reuse RM-13 and RM-14.
The isolated RM-16 branches receive no further bath draws after admission.
Only the small isolated-start check runs under ordinary pytest.
"""

import csv
import json
import sys
from dataclasses import replace
from hashlib import sha256
from itertools import chain
from pathlib import Path
from struct import pack
from typing import Any

from simtheory import encounter_trials as trials
from simtheory import ignited
from simtheory import rm14_core as core
from simtheory.contracts import reactive_bend as b
from simtheory.contracts import reactive_subcycle as sub
from simtheory.contracts.reactive_md import ATCT, PEROXIDE, TRANSFER

RM13_CENTER = "99156c432a7e5cc63a2cfe2ef7432490eeb4ab74748f82f4cc33f421f8568196"
RM13_RECOIL = (12465332904176, 16824120143888, -3292371374512)


def _read(name: str) -> list[dict[str, str]]:
    with Path("runs", name).open(newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def _record(gas: b.State, seed: int, elapsed: int, kelvin: int, period: int) -> bytes:
    return pack("<5Q", seed, elapsed, kelvin, period, len(gas.p)) + pack(
        f"<{3 * len(gas.p)}q", *chain.from_iterable(gas.p)
    )


def _isolated() -> bytes:
    templates = _read("2026-12-29_rm16_templates.tsv")
    rows = _read("2026-12-29_rm16_trials.tsv")
    assert len(rows) == 128
    tape = bytearray()
    for i, row in enumerate(rows[::2]):
        raw = list(map(int, templates[int(row["template"])]["x"].split(",")))
        x = tuple((raw[j], raw[j + 1], raw[j + 2]) for j in range(0, 12, 3))
        gas = b.State(trials.BOX, trials.SP, x, (b.ZERO,) * 4)
        seed = 291601 + i
        last = int(row["draw"])
        for elapsed in range(last + 1):
            center = ignited.redraw(gas, gas.p, seed, elapsed)
            tape.extend(_record(center, seed, elapsed, 1500, 0))
            hit = trials.incident_bin(*trials.incidence(x, center.p)) == int(row["bin"])
            assert hit == (elapsed == last)
        for version, saved in zip((8, 9), rows[2*i:2*i+2], strict=True):
            assert version == int(saved["law"])
            law = ATCT if version == 8 else TRANSFER
            assert (seed, last) == (int(saved["seed"]), int(saved["draw"]))
            assert center.root().hex() == saved["centeredRoot"]
            start = replace(center, p=b.plus(center.p, law.forces(center).kick, -1))
            assert law.genesis(sub.Subcycle(8, start), ignited.BAND).root() == saved["startRoot"]
    return bytes(tape)


def test_legacy_isolated_draws() -> None:
    assert _isolated()


def _box(gas: b.State, rm: int) -> bytes:
    # All three box drivers call _draw with zero kick. The result depends
    # only on seed, elapsed block, atom index, element and target. The
    # deterministic stagger R = 16p - J is applied after this operation.
    tape = bytearray()
    cells: list[dict[str, Any]]
    if rm == 13:
        cells = [dict(period=512, seed=291231, t=16384, recoil=RM13_RECOIL)]
    elif rm == 14:
        cells = [row["audit"] for row in json.loads(Path("runs/2026-12-29_rm14_results.json").read_bytes())["cells"]]
        assert len(cells) == 9
    else:
        assert rm == 18
        cells = [row["prefix"] for row in json.loads(Path("runs/2026-12-30_rm18_results.json").read_bytes())["runs"]]
        assert len(cells) == 11
    targets = {(int(r["P"]), int(r["seed"]), int(r["t"]) - 128): int(r["target_K"])
               for r in _read("2026-12-30_rm18_temperatures.tsv")}
    for row in cells:
        p, seed = row["period"], row["seed"]
        for tick in range(0, 16384 if rm == 14 else row["t"], p):
            kelvin = targets[p, seed, tick] if rm == 18 else 1500
            center = ignited.redraw(gas, gas.p, seed, tick // 8, kelvin=kelvin)
            tape.extend(_record(center, seed, tick // 8, kelvin, p))
            if tick == 0:
                initial = center.momentum()
                if rm == 13:
                    assert center.root().hex() == RM13_CENTER
                else:
                    begin = ignited.redraw(gas, PEROXIDE.forces(gas).kick, seed, 0)
                    state = PEROXIDE.genesis(sub.Subcycle(8, begin), ignited.BAND)
                    assert (state.root(), state.reference) == (row["genesis"], row["a0"])
            if tick + p == row["t"]:
                # Free evolution and each kick conserve total momentum.
                recoil = b.plus((initial,), (center.momentum(),), -1)[0]
                assert recoil == tuple(row["recoil"])
    return bytes(tape)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    gas = core.start(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("xb") as output:
        for rm in (13, 14, 16, 18):
            raw = _isolated() if rm == 16 else _box(gas, rm)
            output.write(raw)
            n = len(raw) // (40 + (4 if rm == 16 else 384) * 24)
            print(f"RM-{rm} {n} draws, {len(raw)} bytes, SHA-256 {sha256(raw).hexdigest()}", flush=True)
