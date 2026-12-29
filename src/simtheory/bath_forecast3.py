"""RM-9 off-ledger equilibrium reference for two temperatures, independent of MD."""

from __future__ import annotations

import json
from decimal import Context, Decimal, localcontext
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import fsum, isfinite
from pathlib import Path
from time import process_time
from types import ModuleType
from typing import Any

from simtheory import bath_forecast2 as grid
from simtheory.chem_equilibrium import KB_EV

PLAN = Path("runs/2026-12-29_rm9_REGISTRATION.md")
PLAN_SHA = "7d60484b6c0fbd00f7c7ddc96718f37e3ff03f46cc6a63c7942a62d81bf21c81"
DEST = Path("runs/2026-12-29_rm9_forecast.json")
TEMPERATURES = (1500, 1200)
H = (1, 0, 2, 0, 1, 2, 1, 2, 1, 0)
O = (0, 1, 0, 2, 1, 1, 2, 2, 0, 1)
TOL = 1e-8
Record = dict[str, Any]


def _grid(kelvin: int) -> ModuleType:
    """Keep the original RM-7 module and all its callers at their original T."""
    if type(kelvin) is not int or kelvin not in TEMPERATURES:
        raise ValueError("temperature outside RM-9")
    # RM-7 reads two module constants in separate quadratures. Load a private
    # namespace for each T so the HH integral and all other weights agree.
    spec = spec_from_file_location("simtheory._rm9_grid", grid.__file__)
    if spec is None or spec.loader is None:
        raise ImportError("RM-7 quadrature source required")
    local = module_from_spec(spec)
    spec.loader.exec_module(local)
    local.__dict__.update(TEMP_K=kelvin, THERMAL=KB_EV * kelvin)
    return local


def oxygen_counts(d: Record, index: int) -> list[float]:
    """Independent EGF using the *published*, rounded cluster volumes.

    A(h,o) is the coefficient of x^h y^o in exp(P), with P the sum of
    labelled cluster weights times x^a y^b/(a! b!). Use d/dy unless
    o == 0. Marking a dimer uses its inner weight. Each unmarked edge
    adds both endpoints to the singles, independently of mass balance.
    """
    h, o = d["atoms_H_O"]
    v = d["volume_A3"]
    with localcontext(Context(prec=60)):
        p = [d["pairs_A3"][s] for s in ("HH", "OO", "OH")]
        k = [Decimal(str(d[tag][index])) for tag in ("K_H2O_A6", "K_HO2_A6", "K_H2O2_A9")]
        factors = (2 * v, 2 * v, v)
        edges = [Decimal(str(a["J"])) / b for a, b in zip(p, factors, strict=True)]
        marked = [Decimal(str(a["I_b"])) / b for a, b in zip(p, factors, strict=True)]
        coeff = [Decimal(1), Decimal(1), *edges, k[0] / (2*v**2), k[1] / (2*v**2), k[2] / (4*v**3)]
        if any(not c.is_finite() or c <= 0 for c in coeff + marked):
            raise ValueError("invalid cluster volume")
        if any(a > b for a, b in zip(marked, edges, strict=True)):
            raise ValueError("negative unmarked edge")
        z = [[Decimal(0)] * (h + 1) for _ in range(o + 1)]
        z[0][0] = Decimal(1)
        for j in range(o + 1):
            for i in range(0 if j else 1, h + 1):
                total = Decimal(0)
                for m, c in enumerate(coeff):
                    a, b = H[m], O[m]
                    tag = b if j else a
                    if tag and i >= a and j >= b:
                        total += tag * c * z[j-b][i-a]
                z[j][i] = total / (j or i)
        ratio = [z[o-O[m]][h-H[m]] / z[o][h] for m in range(8)]
        counts = [c * r for c, r in zip(coeff, ratio, strict=True)]
        for m, weight in enumerate(marked, start=2):
            unmarked = (coeff[m] - weight) * ratio[m]
            counts[0] += H[m] * unmarked
            counts[1] += O[m] * unmarked
            counts[m] = weight * ratio[m]
        return [*map(float, counts), 0.0, 0.0]


def shares(counts: list[float]) -> dict[str, list[float]]:
    """Ratios of expected counts. The final two labels count residual atoms."""
    if (len(counts) != 10 or any(not isfinite(x) or x < 0 for x in counts)
            or any(counts[8:])):
        raise ValueError("invalid disjoint-cluster counts")
    result: dict[str, list[float]] = {}
    for key, weights, total in (("H_share", H, 256), ("O_share", O, 128)):
        atoms = [n * x for n, x in zip(weights, counts, strict=True)]
        if abs(fsum(atoms) - total) > TOL:
            raise ValueError("inconsistent atom total")
        result[key] = [x / total for x in atoms]
    number = fsum(counts[:8])
    result["component_share"] = [x / number for x in counts[:8]]
    return result


def diagnostics(d: Record) -> Record:
    fine, coarse = d["prediction"], d["coarse_prediction"]
    shares(coarse)
    result: Record = shares(fine)
    result["max_abs_partition_error"] = max(
        abs(x - y) for i, values in enumerate((coarse, fine))
        for x, y in zip(values, oxygen_counts(d, i), strict=True)
    )
    return result


def validate(doc: Record) -> bool:
    """Recheck domains, inventory, grid sensitivity and both recurrences."""
    try:
        if doc["plan_sha256"] != PLAN_SHA or doc["quality"] is not True or len(doc["forecasts"]) != 2:
            return False
        for t, d in zip(TEMPERATURES, doc["forecasts"], strict=True):
            if (d["temperature_K"] != t or d["atoms_H_O"] != [256, 128] or d["volume_A3"] != 24**3
                    or tuple(d["labels"]) != grid.LABELS or d["positive_finite_volumes"] is not True
                    or d["trimer_grids_r_s_cos"] != [[r, r, a] for r, a in grid.TRI_GRIDS]
                    or d["points_per_shift"] != [grid.PREFIX, grid.FULL]
                    or len(d["K_H2O2_by_shift_A9"]) != grid.SHIFTS):
                return False
            change = max(abs(x-y) for x, y in zip(d["prediction"], d["coarse_prediction"], strict=True))
            if not (0 <= d["max_abs_grid_change"] <= 0.25 and abs(change - d["max_abs_grid_change"]) <= TOL):
                return False
            checks = diagnostics(d)
            if checks["max_abs_partition_error"] > TOL or any(d[key] != val for key, val in checks.items()):
                return False
        return True
    except (ArithmeticError, KeyError, TypeError, ValueError, IndexError):
        return False


def main() -> None:
    cpu = process_time()
    if sha256(PLAN.read_bytes()).hexdigest() != PLAN_SHA:
        raise ValueError("broken RM-9 registration")
    rows: list[Record] = []
    for t in TEMPERATURES:
        d = _grid(t).forecast()
        d.update(diagnostics(d))
        rows.append(d)
        print(t, *d["labels"])
        for key in ("prediction", "component_share", "H_share", "O_share"):
            print(key, *d[key])
        print("grid change", d["max_abs_grid_change"], "partition error", d["max_abs_partition_error"])
    result: Record = dict(plan_sha256=PLAN_SHA, forecasts=rows, quality=True)
    result["quality"] = validate(result)
    payload = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")
    with DEST.open("xb") as stream:
        stream.write(payload)
    print("Q", result["quality"], "forecast SHA-256", sha256(payload).hexdigest(), DEST)
    print("CPU seconds", process_time() - cpu)


if __name__ == "__main__":
    main()
