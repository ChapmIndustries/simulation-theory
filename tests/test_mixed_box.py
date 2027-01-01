"""RM-36 native-free checks for shared census, thermostat, ledger and published artifacts."""

from __future__ import annotations

import csv
import json
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import pytest

from experiments import mixed_box as run
from simtheory import mixed_reference as ref
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import MIXED_CHEMISTRY, mixed

PREFIX = run.ROOT / "runs" / "2026-12-31_rm36_"


def table(suffix: str) -> list[dict[str, str]]:
    with Path(f"{PREFIX}{suffix}.tsv").open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_registered_genesis_and_contact() -> None:
    assert sha256(run.REG_FILE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == run.REG
    f = run.prepare()
    assert f.root() == "820b6f0c92f6356a80d65346a4ccdaecf94514835fd5df9c29931419add56b48"
    assert tuple(f.species.count(e) for e in range(4)) == (67, 103, 32, 24)
    ev = f.forces()
    assert {k: n for k, n in run.census(f, ev).items() if n} == run.INITIAL
    g, q, r, _ = run.contact(f, ev)
    assert run.add(g.momentum(), r) == f.momentum()
    assert (f.energy() - g.energy()) * run.DEN == q
    assert run.energy(g, ev) == g.energy() * run.DEN
    assert g.x == f.x and g.species == f.species and g.root() != f.root()
    assert run.contact(f, ev)[0] == g
    assert table("replay")[0]["initial_root"] == g.root()
    with pytest.raises(ArithmeticError, match="clock"):
        run.contact(replace(g, tick=16), ev)


def test_component_identity_is_more_than_a_formula() -> None:
    sp = (0, 0, 1, 1, 1, 3, 2, 1, 1, 0)
    f = mixed.Frame(18 * b.Q, sp, (b.ZERO,) * len(sp), (b.ZERO,) * len(sp))

    def measure(*links: b.Edge) -> dict[str, int]:
        return {k: n for k, n in run.census(f, b.Evaluation(0, f.p, links)).items() if n}

    assert measure((0, 2), (1, 2), (3, 5), (4, 5), (6, 7), (8, 9)) == {"H2O": 1, "CO2": 1, "NO": 1, "OH": 1}
    assert measure((0, 2), (1, 2), (3, 5), (4, 5), (6, 7), (8, 9), (2, 3)) == {"other_atoms": 6, "NO": 1, "OH": 1}
    assert measure((0, 1), (0, 2), (3, 4), (4, 5), (6, 7), (8, 9)) == {"other_atoms": 6, "NO": 1, "OH": 1}


def test_block_energy_with_independent_work_and_bad_interior() -> None:
    q = b.Q
    sp = (3, 1, 1, 0, 2)
    x = ((0, 0, 0), (17 * q, 0, 0), (q, q, 0), (q, 2 * q, 0), (8 * q, 0, 0))
    f = mixed.Frame(18 * q, sp, x, (b.ZERO,) * len(sp), seed=75)
    origin = run.energy(f, f.forces())
    f, heat, _, _ = run.contact(f, f.forces())
    start = run.energy(f, f.forces())
    rec = MIXED_CHEMISTRY.audit_block(MIXED_CHEMISTRY.genesis(f, Fraction(1, 10)))
    raw = bytearray()
    previous = f.forces()
    for t, e in enumerate(rec.energies):
        work = 0
        if t:
            f = f.step()
            current = f.forces()
            work = 1024 * run.BASE * (current.potential - previous.potential)
            work += sum(
                2 * run.FAC[z] * b.dot(p, run.add(j, k))
                for z, p, j, k in zip(sp, f.p, previous.kick, current.kick, strict=True)
            )
            previous = current
        raw.extend(e.to_bytes(16, "little", signed=True))
        raw.extend(work.to_bytes(16, "little", signed=True))
    gas, defect, peak = run.audit(bytes(raw), start, heat, 0, origin)
    assert gas + heat + defect == origin and peak == max(abs(e - start) for e in rec.energies)
    with pytest.raises(ArithmeticError, match="joint"):
        run.audit(bytes(raw), start, heat + 1, 0, origin)
    with pytest.raises(ArithmeticError, match="short"):
        run.audit(bytes(raw[:-32]), start, heat, 0, origin)
    for i in (0, 3 * 32, 4 * 32 + 16):
        bad = bytearray(raw)
        bad[i] ^= 1
        with pytest.raises(ArithmeticError, match="work"):
            run.audit(bytes(bad), start, heat, 0, origin)


def test_published_audit_and_replay() -> None:
    first, second = table("replay")
    assert first["run"] == "first" and second["run"] == "replay"
    assert first["identical"] == "1"
    assert {k: v for k, v in first.items() if k != "run"} == {k: v for k, v in second.items() if k != "run"}
    assert int(first["den"]) == run.DEN
    assert first["registration"] == run.REG
    data = Path(f"{PREFIX}audit.tsv").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == first["audit_sha256"]
    audit = table("audit")
    assert len(audit) == run.POINTS[-1] // run.PERIOD
    for i, row in enumerate(audit, 1):
        assert int(row["tick"]) == i * run.PERIOD
        assert sum(int(row[k]) for k in ("gas", "heat", "defect")) == int(first["energy0"])
        assert abs(int(row["defect"])) <= int(row["peak_abs_segment"])
    peak = max(int(row["peak_abs_segment"]) for row in audit)
    assert peak == int(first["max_residual"])
    assert (10 * peak <= run.DEN) == (first["energy_band"] == "PASS")
    assert first["root"] == audit[-1]["root"]
    assert int(first["blocks"]) == 98304


def test_explorer_and_frozen_gates(tmp_path: Path) -> None:
    data = Path(f"{PREFIX}series.json").read_bytes()
    assert len(data) < 2_000_000
    payload = json.loads(data)
    first = table("replay")[0]
    assert payload["registration_sha256"] == run.REG and payload["root"] == first["root"]
    snaps = payload["snapshots"]
    ticks = list(range(0, run.POINTS[-1] + 1, 4096))
    assert list(run.POINTS) == payload["checkpoints"]
    assert [s["tick"] for s in snaps] == ticks
    path = tmp_path / "census.tsv"
    fields = (*ref.SPECIES, "C", "other_atoms")
    run.write_table(path, [{"tick": s["tick"], **{k: s["counts"][k] for k in fields}} for s in snaps])
    assert sha256(path.read_bytes()).hexdigest() == first["census_sha256"]
    counts = run._census(path, ticks)
    scores = table("scores")
    assert [(int(row["tick"]), row["species"]) for row in scores] == [
        (t, s) for t in run.POINTS for s in ("H2O", "OH", "CO2", "NO")
    ]
    # Recompute the reference from the same counts independently of the stored series.
    means = ref.integrate(run.INITIAL, run.SIDE, [0, *run.POINTS])
    for row in scores:
        t, s = int(row["tick"]), row["species"]
        mu = means[t][s]
        assert float(row["expected"]) == pytest.approx(mu, abs=1e-10)
        assert snaps[t // 4096]["expected"][s] == float(row["expected"])
        lo, hi = ref.band(mu)
        assert (lo, hi) == pytest.approx((float(row["lo"]), float(row["hi"])), abs=1e-10)
        assert int(row["observed"]) == counts[t][s]
        assert row["status"] == ("PASS" if lo <= counts[t][s] <= hi else "FAIL")
    with pytest.raises(ArithmeticError, match="incomplete"):
        run._census(path, ticks[:-1])
