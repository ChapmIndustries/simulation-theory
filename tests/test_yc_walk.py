"""WE-AB-3 independent worked cases, exact decision and frozen evidence."""

import hashlib
import json
import struct
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any
from types import SimpleNamespace

import pytest

from impl import gauge_walk_hw3_ref as ref


def test_arms_and_mixer() -> None:
    for kind, plus in {"K": (8, 10, 4, 2), "Y": (4, 8, 4, 0), "X": (4, 2, 0, 2), "single": (4, 4, 4, 4)}.items():
        for f, num in enumerate(plus):
            row = ref.walk(kind, f)
            assert row["F"] == f and row["orientation"] == [f, 0]
            assert row["numerators"] == [num, row["denominator"] - num]
            assert row["weights"][1:-1] == [row["weights"][0] * 2] * 8
    assert ref.walk("K", 1)["amplitudes"] == [(1, 3), (1, 1)]
    outer = ref.walk("X", 2, True)
    assert outer["F"] == 0 and outer["frame"] != ref.walk("X", 0)["frame"]
    assert outer["numerators"] == [4, 0]
    bad = ((1,) + (0,) * 11,) + ((0,) * 12,) * 9
    with pytest.raises(ValueError, match="curl"):
        ref.curls(ref.lift(bad), bad)


def test_rounding_every_attainable_count() -> None:
    with localcontext() as ctx:
        ctx.prec = 80
        n, z = ref.N, Decimal("3.5")
        for k in range(n + 1):
            a = 2 * k + z * z
            b = z * (z * z + Decimal(4 * k * (n - k)) / n).sqrt()
            d = 2 * (n + z * z)
            lower = ((a - b) * ref.GRID / d).to_integral_value(rounding=ROUND_FLOOR)
            upper = ((a + b) * ref.GRID / d).to_integral_value(rounding=ROUND_CEILING)
            assert ref.interval(k) == (lower, upper)
    with pytest.raises(ValueError):
        ref.interval(True)


def test_frozen_evidence() -> None:
    data = json.loads(Path("runs/quantum/2026-12-30_yc.json").read_bytes())
    assert ref.sha(ref.compact(data["manifest"])) == data["sha256"] == ref.MANIFEST
    assert data["bound_ns"] == 18745600000 and data["shots"] == 36864
    ideals: dict[str, Fraction] = {}
    for key, logical, native, shots in data["manifest"]:
        row = data["cases"][key]
        assert shots == ref.N
        assert ref.sha(row["logical"]["qasm"]) == logical
        assert ref.sha(row["native"]["qasm"]) == native
        assert row["timing"]["total_ns"] <= 400000
        ideals[key] = Fraction(row["probabilities"][0])
    for batch in data["batches"].values():
        counts = {key: bits.count("0") for key, bits in batch["words"].items()}
        assert counts == batch["zeros"]
        assert all(len(bits) == ref.N and set(bits) <= set("01") for bits in batch["words"].values())
        # Serialized Wilson pairs are arrays. Compare in the saved JSON domain.
        scores = json.loads(ref.compact(ref.score(counts, ideals)))
        assert all(batch[key] == val for key, val in scores.items()) and scores["decision"] == "PASS"
        counts["Y1"], counts["Y3"] = counts["Y3"], counts["Y1"]
        assert ref.score(counts, ideals)["decision"] == "FAIL"
        counts.pop("Outside")
        with pytest.raises(ValueError, match="case set"):
            ref.score(counts, ideals)


def test_timing_rejects_bad_or_over_budget_delay() -> None:
    for delay in (None, -1.0, float("nan"), 0.0004):
        fake = SimpleNamespace(
            configuration=lambda d=delay: SimpleNamespace(default_rep_delay=d),
            target={"reset": {(0,): SimpleNamespace(duration=1e-6)}},
        )
        with pytest.raises(ValueError):
            ref.timing(SimpleNamespace(data=[]), fake)


# Post-freeze adapter. Keep project serialization out of the clean-room module.
def em_root(name: str, case: dict[str, Any]) -> str | None:
    if case["model"] is None:
        return None
    # lattice_em.py v0.1 codec: 4 unsigned words and 5 signed grids, row major.
    flux = case["f"]
    z = [[0] * 12 for _ in range(10)]
    b = [row.copy() for row in z]
    b[4][9 if name == "Outside" else 4], b[4][8] = flux, -flux
    assert ref.sha(ref.compact([12, 10, 0, z, z, b])) == case["model"]["frame"]
    root = hashlib.blake2b(struct.pack("<4Q", 2, 12, 10, 0), digest_size=32, person=b"st-em-root")
    for grid in (z, z, b, z, z):
        for row in grid:
            root.update(struct.pack("<12q", *row))
    return root.hexdigest()


def project_batch(batch: dict[str, Any], cases: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    slack: dict[str, str] = {}
    contrasts: dict[str, str] = {}
    for key, c in cases.items():
        lo, hi = batch["bounds"][key]
        k = batch["zeros"][key]
        rows.append(
            {
                "case": key,
                "counts": {"0": k, "1": batch["ones"][key]},
                "L": str(Fraction(lo, ref.GRID)),
                "U": str(Fraction(hi, ref.GRID)),
                "mean": c["mean_zeros"],
                "deviation": str(k - Fraction(c["mean_zeros"])),
            }
        )
        slack[key] = str(min(Fraction(batch["margins"][key + s]) for s in (" low", " high")))
    for pair, threshold in (
        ("K1-K0", 5),
        ("K0-K2", 5),
        ("K2-K3", 5),
        ("X0-Xpi", 80),
        ("Y1-Y3", 80),
        ("K1-K3", 50),
        ("K0-K2", 20),
    ):
        label = f"{pair}>{threshold}%"
        contrasts[label] = batch["contrasts"][pair]
        slack[label] = batch["margins"]["K0-K2 adjacent" if label == "K0-K2>5%" else pair]
    slack["repeat"] = batch["margins"]["repeat"]
    return dict(
        bits=[batch["words"][key] for key in cases],
        score=dict(
            lower_contrasts=contrasts,
            rows=rows,
            slack=slack,
            repeat_upper=batch["contrasts"]["repeat"],
            max_abs_error=batch["max_departure"],
            verdict=batch["decision"],
        ),
    )


def xc_schema(data: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    inclusive: list[int] = []
    cases = data["cases"]
    for key, c in cases.items():
        logical, native = c["logical"], c["native"]
        rows.append(
            dict(
                case=key,
                depth=[logical["depth"], native["depth"]],
                em_root=em_root(key, c),
                ideal=c["probabilities"][0],
                qasm3=[logical["qasm"], native["qasm"]],
                sha256=[logical["sha256"], native["sha256"]],
            )
        )
        inclusive.append(c["timing"]["total_ns"] * 1000)
    sw = {k.replace("-", "_"): v for k, v in data["pins"].items()}
    sw["python"] = "3.12.16"  # producing interpreter of the frozen packet
    reg = Path("runs/2026-12-30_gauge_walk_hw3_REGISTRATION.md")
    timing = dict(
        inclusive_ps=inclusive,
        baseline_us=data["baseline_ns"] // 1000,
        upper_us=data["bound_ns"] // 1000,
        serial_us=2_000_000 + (data["serial_ns"] + 999) // 1000,
    )
    return dict(
        kind="local",
        registration=hashlib.sha256(reg.read_bytes()).hexdigest(),
        qpu_seconds=0,
        seed=20261230,
        shots=ref.N,
        manifest=data["sha256"],
        software=sw,
        snapshot=list(data["snapshots"].values()),
        timing=timing,
        circuits=rows,
        fake_fez=project_batch(data["batches"]["noisy"], cases),
        ideal=project_batch(data["batches"]["ideal"], cases),
    )


def leaves(value: Any, path: str = "") -> dict[str, str]:
    # Retain container types and lengths, list order, nulls and exact JSON scalar types.
    result: dict[str, str] = {}
    if isinstance(value, dict | list):
        result[path] = f"{type(value).__name__}[{len(value)}]"
        items = value.items() if isinstance(value, dict) else enumerate(value)
        for key, item in items:
            result.update(leaves(item, f"{path}/{key}"))
    else:
        result[path] = ref.compact(value)
    return result


def test_every_xc_field() -> None:
    ours = Path("runs/quantum/2026-12-30_yc.json").read_bytes()
    assert hashlib.sha256(ours).hexdigest() == "262f5377f8c4414a2fd55a72d53b8e8b66859bd3ddf7b1384c6f9e02ccb0a237"
    xc = Path("runs/quantum/2026-12-30_gauge_walk_hw3.json").read_bytes()
    rebuilt = xc_schema(json.loads(ours))
    a, b = leaves(rebuilt), leaves(json.loads(xc))
    diff = [(k, a.get(k), b.get(k)) for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
    print("path, YC projection, XC", diff)
    print("typed paths", len(a), len(b))
    for key in sorted(rebuilt):
        items = leaves(rebuilt[key])
        print(key, "scalars", sum(not v.startswith(("dict[", "list[")) for v in items.values()), "paths", len(items))
    raw = (json.dumps(rebuilt, separators=(",", ":"), sort_keys=True) + "\n").encode("ascii")
    print("projected packet", len(raw), hashlib.sha256(raw).hexdigest())
    assert not diff and raw == xc
