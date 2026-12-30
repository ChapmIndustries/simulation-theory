"""Off-ledger RM-20 scorer. Run from the repository root.

PYTHONPATH=src:. python -m experiments.rm20_score rm15.tsv case4.tsv ar.tsv

Units are Å, fs, eV and cm³ molecule⁻¹ s⁻¹. All denominators include
misses. The case 2 residence flag is never scored as a stabilized product.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
from collections.abc import Iterator
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import fmean
from typing import NamedTuple

from experiments.reactive_md_rm15 import CHANNELS, RAW, WAIT, WITH_DIGEST, check_digest, initial_state, launch
from experiments.rm15_score import ROOT, ROOT17, Campaign, Observation, read, scale, wilson
from simtheory import kinetics_reference as ref
from simtheory import qct

OUT = Path("runs/2026-12-30_rm20")
ARCHIVE = "39b7a18923ba26c7fde8fa7fbffefd1048cd94246f08e9149fabfcdb96c22c10"
RATES17 = "5559193575f5bda926545f5e396b6b3439e0c3fc4ad1893a858ee1d1fbf78b81"
T = 1500
LAWS = (9, 13, 12)  # TRANSFER, RC only, full
SIDES = (32, 20, 14)
MASK = 1 << 6
HORIZON = math.ceil(500 / qct.DT)
CAP = math.floor(3000 / qct.DT)
AR = "case L T index b E ticks contact ar_tick duration complete clear internal gain hit dE".split()
Record = dict[str, str | int | float]


def digest(path: Path) -> str:
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    h = hashlib.sha256(b"".join(sorted(lines))).hexdigest()
    print(path, "rows", len(lines) - 1, "bytes", len(raw), "sha256", hashlib.sha256(raw).hexdigest(),
          "sorted_including_header", h)
    return h


def rows(path: Path, header: list[str], groups: tuple[int, ...], n: int) -> Iterator[tuple[int, int, list[str]]]:
    """Check the exact grid and, if supplied, every case-4 digest against TRANSFER."""
    seen: set[tuple[int, int]] = set()
    starts: dict[int, str] = {}
    with path.open() as f:
        reader = csv.reader(f, delimiter="\t")
        actual = next(reader, None)
        has_digest = header == RAW and actual == WITH_DIGEST
        if actual is None or (not has_digest and actual != header):
            raise ValueError(f"bad header: {path}")
        for r in reader:
            if len(r) != len(actual):
                raise ValueError("partial row")
            a, b, t, i = map(int, r[:4])
            group, valid = (a, b == 4) if header == RAW else (b, a == 5)
            if not valid or group not in groups or t != T or not 0 <= i < n or (group, i) in seen:
                raise ValueError(f"unexpected or duplicate row: {r[:4]}")
            if has_digest:
                value = r.pop()
                check_digest(value)
                if i not in starts:
                    starts[i] = initial_state(launch(9, 4, T, i)[0])[0]
                if value != starts[i]:
                    raise ValueError("case 4 start_sha256 differs from TRANSFER")
            seen.add((group, i))
            yield group, i, r
    if len(seen) != len(groups) * n:
        raise ValueError(f"missing starts: {path}")


def controls(archive: Campaign) -> list[Record]:
    """A five-distinct-role term has empty support on these entire state spaces.

    Both the scalar sum and all its perturbed evaluations are empty. Thus
    staggering, kick-drift and every observer agree by induction. Counts past
    the rerun prefixes are from RM-17, not additional trajectory executions.
    """
    path = Path(f"{ROOT17}_rates.tsv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != RATES17:
        raise ValueError("changed RM-17 archive")
    with path.open() as f:
        old = {int(r["ch"]): r for r in csv.DictReader(f, delimiter="\t") if r["law"] == "9" and int(r["T"]) == T}
    out: list[Record] = []
    for c, n in enumerate((2800, 5000, 3000, 1150)):
        prefix = archive[9, c, T]
        if len(qct.SP[c]) >= 5 or len(prefix) != n:
            raise ValueError("invalid shared-control scope")
        for ch in CHANNELS[c]:
            mask = 1 << ch
            kept = [bool(o.valid & mask) for o in prefix]
            full, total = int(old[ch]["n"]), int(old[ch]["hits"])
            out.append(dict(case=c, channel=ch, observable="residence" if ch == 7 else "retained",
                            rerun_n=n, rerun_hits=sum(kept), rerun_capture=sum(o.contact >= 0 for o in prefix),
                            rerun_intact_escape=sum(o.status == 0 for o in prefix),
                            rerun_clock_started=sum(bool(o.separated & mask) for o in prefix),
                            rerun_outer=sum(o.impact >= 0.9 * qct.RADIUS[c] for o in prefix),
                            rerun_outer_hits=sum(bool(o.valid & mask) and o.impact >= 0.9 * qct.RADIUS[c]
                                                 for o in prefix),
                            RM17_n=full, RM17_hits9=total,
                            by_identity_hits12=total, by_identity_discordant=0))
    return out


def case4(path: Path, archive: Campaign) -> dict[int, list[Observation]]:
    data: dict[tuple[int, int], Observation] = {}
    baseline = archive[9, 4, T]
    for law, i, r in rows(path, RAW, LAWS, 1450):
        o = Observation._make((float(r[4]), float(r[5]), *map(int, r[6:-1]), float(r[-1])))
        rng = Random(((1520261229 * 10000 + T) * 8 + 4) * 10000000 + i)
        b = 5.6 * math.sqrt(rng.random())
        e = -(qct.KB * T) * (math.log(1 - rng.random()) + math.log(1 - rng.random()))
        if (o.impact, o.energy) != (b, e):
            raise ValueError("unpaired case 4 start")
        if (o.status not in range(4) or o.seen & ~MASK or o.separated & ~o.seen or o.valid & ~o.separated
                or bool(o.valid) != (o.best1 >= WAIT) or bool(o.valid) != (o.status == 1)
                or not -1 <= o.contact <= o.ticks or (o.seen and o.contact < 0) or not math.isfinite(o.drift)):
            raise ValueError("invalid channel 6 observation")
        if law == 9 and i < len(baseline) and o._replace(common=baseline[i].common) != baseline[i]:
            raise ValueError("changed overlapping TRANSFER trajectory")
        data[law, i] = o
    groups = {law: [data[law, i] for i in range(1450)] for law in LAWS}
    for base, rc, trial in zip(groups[9], groups[13], groups[12], strict=True):
        if trial.common and not (trial == rc == base._replace(common=1)):
            raise ValueError("inconsistent shared path")
    if sum(bool(o.valid) for o in groups[9]) != 73:
        raise ValueError("could not reproduce RM-17 control")
    return groups


def estimate(hits: int, n: int, factor: float, reference: float) -> Record:
    low, high = (x * factor for x in wilson(hits, n))
    k = factor * hits / n
    return dict(n=n, hits=hits, fraction=hits / n, k=k, k_lo=low, k_hi=high, ref=reference,
                ratio=k / reference, ratio_lo=low / reference, ratio_hi=high / reference)


def annulus(impacts: list[float], hits: list[bool], case: int) -> Record:
    radius = qct.RADIUS[case]
    outer = [h for b, h in zip(impacts, hits, strict=True) if b >= 0.9 * radius]
    upper = wilson(sum(outer), len(outer))[1] if outer else 1.0
    return dict(outer=len(outer), outer_hits=sum(outer), outer_k95=0.19 * scale(case, T) * upper,
                max_hit_b=max((b for b, h in zip(impacts, hits, strict=True) if h), default=-1.0))


def channel6(law: int, group: list[Observation]) -> Record:
    hits = [bool(o.valid & MASK) for o in group]
    captured = [o for o in group if o.contact >= 0]
    rate = estimate(sum(hits), len(group), scale(4, T), ref.k(6, T))
    return dict(law=law, **rate, point_in2=int(0.5 <= float(rate["ratio"]) <= 2),
                wholly_in2=int(float(rate["ratio_lo"]) >= 0.5 and float(rate["ratio_hi"]) <= 2),
                capture=len(captured), intact_escape=sum(o.status == 0 for o in group),
                return_after_capture=sum(o.status == 0 for o in captured),
                formed=sum(bool(o.seen & MASK) for o in group),
                separated=sum(bool(o.separated & MASK) for o in group),
                hits_per_capture=sum(hits) / len(captured) if captured else ".",
                unresolved=sum(o.status == 2 for o in group), pre_timeout=sum(o.status == 3 for o in group),
                mean_after_contact_fs=fmean((o.ticks - o.contact) * qct.DT for o in captured) if captured else ".",
                **annulus([o.impact for o in group], hits, 4),
                max_abs_dE=max(abs(o.drift) for o in group), ticks=sum(o.ticks for o in group),
                common_flag=sum(o.common for o in group))


class Argon(NamedTuple):
    impact: float
    ticks: int
    contact: int
    ar_tick: int
    duration: int
    complete: int
    clear: int
    internal: float
    gain: float
    hit: int
    drift: float

    def check(self) -> None:
        if (self.complete not in (0, 1) or self.clear not in (0, 1)
                or not -1 <= self.contact <= self.ticks or not 0 <= self.duration <= self.ticks
                or (self.ar_tick != -1 and not 0 <= self.contact <= self.ar_tick <= self.ticks)
                or (self.complete and self.contact < 0)
                or not all(map(math.isfinite, (self.internal, self.gain, self.drift)))):
            raise ValueError("invalid Ar observation")
        if (self.contact > CAP or (self.contact < 0 and (self.duration or self.ticks > CAP))
                or (self.contact >= 0 and not self.duration <= self.ticks - self.contact <= HORIZON)
                or (self.complete and self.ticks - self.contact != HORIZON)):
            raise ValueError("invalid Ar clock")
        if self.hit != int(self.complete and self.duration >= WAIT and self.ar_tick >= 0
                           and self.clear and self.internal < -5.127):
            raise ValueError("inconsistent Ar stabilization gates")


def case5(path: Path, archive: Campaign) -> dict[int, list[Argon]]:
    data: dict[tuple[int, int], Argon] = {}
    for side, i, r in rows(path, AR, SIDES, 1024):
        start = archive[9, 2, T][i]
        if (float(r[4]), float(r[5])) != (start.impact, start.energy):
            raise ValueError("unpaired Ar start")
        o = Argon._make((float(r[4]), *map(int, r[6:12]), float(r[12]), float(r[13]), int(r[14]), float(r[15])))
        o.check()
        data[side, i] = o
    return {side: [data[side, i] for i in range(1024)] for side in SIDES}


def troe(density: float) -> tuple[float, float, float]:
    """Li et al., DOI 10.1002/kin.20026, §3 and Table I, reaction 9d.

    Return reduced pressure, limiting and effective molecule-based rates.
    Ar is the bath. Use the explicit 248 K fit over rounded 0.49 kcal/mol.
    """
    if density < 0 or not math.isfinite(density):
        raise ValueError("Ar number density")
    k0 = 9.04e19 * T ** -1.5 * math.exp(-248 / T)
    kinf = 1.48e12 * T ** 0.60
    pr = k0 * (density / ref.NA) / kinf
    if not pr:
        return 0.0, kinf / ref.NA, 0.0
    g = math.log10(0.5)
    z = math.log10(pr) - 0.4 - 0.67 * g
    d = 0.75 - 1.27 * g - 0.14 * z
    f = 10 ** (g * d**2 / (d**2 + z**2))
    return pr, kinf / ref.NA, kinf / ref.NA * (pr / (1 + pr)) * f


def argon(side: int, group: list[Argon]) -> Record:
    density = 4e24 / side**3
    pr, kinf, kt = troe(density)
    hits = [bool(o.hit) for o in group]
    rate = estimate(sum(hits), len(group), scale(2, T), kt)
    horizon = [o for o in group if o.complete]
    durable = [o for o in horizon if o.duration >= WAIT]
    interacted = [o for o in durable if o.ar_tick >= 0]
    clear = [o for o in interacted if o.clear]
    return dict(L=side, nAr_cm3=density, p_ideal_atm=density * 1e6 * 1.380649e-23 * T / 101325,
                **rate, Pr=pr, kinf=kinf, k_over_kinf=float(rate["k"]) / kinf, troe_over_kinf=kt / kinf,
                capture=sum(o.contact >= 0 for o in group), any_ar=sum(o.ar_tick >= 0 for o in group),
                horizon=len(horizon), then_durable=len(durable), then_ar=len(interacted), then_clear=len(clear),
                then_bound=sum(o.internal < -5.127 for o in clear),
                mean_endpoint_duration_fs=fmean(o.duration * qct.DT for o in horizon) if horizon else ".",
                max_endpoint_duration_fs=max((o.duration * qct.DT for o in horizon), default=0.0),
                mean_HOO_loss_eV=fmean(o.gain for o in horizon) if horizon else ".",
                mean_hit_loss_eV=fmean(o.gain for o in group if o.hit) if any(hits) else ".",
                **annulus([o.impact for o in group], hits, 2),
                max_abs_dE=max(abs(o.drift) for o in group), ticks=sum(o.ticks for o in group))


def pairs(label: str, groups: dict[int, list[bool]]) -> Iterator[Record]:
    for a, b in combinations(groups, 2):
        count = [0] * 4
        for u, v in zip(groups[a], groups[b], strict=True):
            count[2 * int(u) + int(v)] += 1
        neither, only_b, only_a, both = count
        yield dict(measure=label, A=a, B=b, neither=neither, only_A=only_a, only_B=only_b, both=both,
                   delta_B_minus_A=(only_b - only_a) / sum(count))


def save(name: str, records: list[Record]) -> None:
    path = Path(f"{OUT}_{name}.tsv")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, list(records[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for record in records:
            writer.writerow({k: f"{v:.12g}" if isinstance(v, float) else v for k, v in record.items()})
    print(path)
    print(path.read_text(), end="")


def main(rm15: Path, case4_path: Path, ar_path: Path) -> None:
    if digest(rm15) != ARCHIVE:
        raise ValueError("RM-15 sorted bytes mismatch")
    digest(case4_path)
    digest(ar_path)
    archive = read(rm15, Path(f"{ROOT}_plan.tsv"))
    checks = controls(archive)
    g = case4(case4_path, archive)
    bath = case5(ar_path, archive)
    six = [channel6(law, group) for law, group in g.items()]
    ar = [argon(side, group) for side, group in bath.items()]
    discordance = [
        *pairs("capture_law", {k: [o.contact >= 0 for o in v] for k, v in g.items()}),
        *pairs("retain_law", {k: [bool(o.valid) for o in v] for k, v in g.items()}),
        *pairs("stabilize_L", {k: [bool(o.hit) for o in v] for k, v in bath.items()}),
    ]
    save("controls", checks)
    save("channel6", six)
    save("argon", ar)
    save("pairs", discordance)
    low, mid, high = (int(r["hits"]) for r in ar)
    print("strictly increasing Ar hit fraction", low < mid < high)
    print("RM-20", "PASS" if next(r["point_in2"] for r in six if r["law"] == 12) else "FAIL",
          "conditional on the five-role identity and dispatch checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("rm15", "case4", "ar"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    main(args.rm15, args.case4, args.ar)
