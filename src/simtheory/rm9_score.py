"""RM-9 gates on matched, replay-checked summaries. No floating-point comparisons."""

from typing import Any

from simtheory.contracts import heat_bath2 as h
from simtheory.water_census import balanced

END = 655360
GROUP = 16384
WINDOW = 4 * GROUP
TEMP_DEN = 6 * h.DEN * 384 * h.KB_NUM * WINDOW


def _ints(row: object, n: int) -> bool:
    return type(row) is list and len(row) == n and all(type(x) is int for x in row)


def _read(a: dict[str, Any], side: str) -> tuple[int, int]:
    """Check internal consistency, not provenance. Return water sum and T numerator."""
    keys = ("tick", "initial", "final", "heat", "defect", "peak_defect", "hits")
    if a.get("side") != side or any(type(a.get(k)) is not int for k in keys):
        raise ValueError("arm or integer field")
    t = a["tick"]
    if t % 4096 or not 28672 + WINDOW <= t <= END or not 0 <= a["hits"] <= 384 * (t - 4096):
        raise ValueError("invalid duration or hit count")
    if a["final"] + a["heat"] + a["defect"] != a["initial"] or a["peak_defect"] < abs(a["defect"]):
        raise ValueError("energy receipt")
    if not _ints(a.get("momentum"), 3) or not _ints(a.get("recoil"), 3):
        raise ValueError("momentum shape")
    if any(x + y for x, y in zip(a["momentum"], a["recoil"], strict=True)):
        raise ValueError("joint momentum")
    for key in ("gas_root", "ledger_root", "checkpoint_trace"):
        value = a.get(key)
        if type(value) is not str or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("invalid digest")
    if not _ints(a.get("counts"), 10) or not balanced(tuple(a["counts"]), 256, 128):
        raise ValueError("endpoint inventory")
    if type(a.get("quarters")) is not list or len(a["quarters"]) != 4:
        raise ValueError("four quarter sums required")
    water = kinetic = 0
    for i, row in enumerate(a["quarters"]):
        if not _ints(row, 12) or row[10] < 0 or not balanced(tuple(row[:10]), 256 * GROUP, 128 * GROUP):
            raise ValueError("quarter inventory or kinetic sum")
        # The final quarter includes the reported endpoint. Remove that tick
        # before testing whether the remaining majority count is possible.
        n, w, m = GROUP, row[5], row[11]
        if i == 3:
            if any(x < y for x, y in zip(row[:10], a["counts"], strict=True)):
                raise ValueError("missing endpoint")
            n -= 1
            w -= a["counts"][5]
            m -= int(a["counts"][5] >= 65)
        if not (0 <= m <= n and 65 * m <= w <= 128 * m + 64 * (n - m)):
            raise ValueError("impossible majority count")
        water += row[5]
        kinetic += row[10]
    return water, kinetic * h.KB_DEN


def score(r: dict[str, Any], p: dict[str, Any], quality: bool) -> dict[str, bool]:
    """I presumes the driver already checked the path, prefixes and replays."""
    if type(r) is not dict or type(p) is not dict or type(quality) is not bool:
        raise ValueError("wrong input type")
    wr, tr = _read(r, "R")
    wp, tp = _read(p, "P")
    if r["tick"] != p["tick"] or r["hits"] != p["hits"]:
        raise ValueError("unmatched time or common collision masks")
    er, ep = r["counts"][5], p["counts"][5]
    gates = dict(
        Q=quality,
        I=r["tick"] == END,
        E=100 * max(r["peak_defect"], p["peak_defect"]) <= 96 * h.DEN,
        T=min(r["heat"], p["heat"]) > 0 and all(1350 * TEMP_DEN <= t <= 1650 * TEMP_DEN for t in (tr, tp)),
        C=abs(er - ep) <= 8 and abs(wr - wp) <= 8 * WINDOW,
        W=er > 65 and wr > 64 * WINDOW,
    )
    return {**gates, "PASS": all(gates.values())}
