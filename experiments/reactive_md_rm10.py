"""RM-10. Run from repo root, PYTHONPATH=src:. One process per trajectory."""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from time import process_time

from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md import ADAPTIVE as old
from simtheory.contracts import reactive_subcycle as sub

from simtheory.ignited import (
    BAND, KB as KB, LENGTH, ORIGINAL as ORIGINAL, PLAN as PLAN, REG, RESET, STRIDE, Row,
    census, check, check_plan, emit, initial, redraw, source, temp,
)

def prepare(dest: Path) -> None:
    check_plan()
    tic = process_time()
    state = law.State.start(source(), BAND)
    h = sha256()
    high = 0
    last = state.reference
    for k in range(3072):
        receipt = old.audit_block(state)
        check(receipt.energies[0] == last, "preparation continuity")
        last = receipt.energies[-1]
        high = max(high, max(abs(a - state.reference) for a in receipt.energies))
        h.update(bytes.fromhex(receipt.root()))
        state = receipt.state
        check(state.height == k + 1 and state.cycle.frame.momentum() == b.ZERO, "preparation")
        if (k + 1) % 512 == 0:
            emit(prepared=k + 1, peak=high, cpu=process_time() - tic, trace=h.hexdigest())
        check(process_time() - tic < 1800, "preparation CPU")
    gas = state.cycle.frame
    with dest.open("x") as out:
        json.dump(dict(x=gas.x, p=gas.p, root=state.root(), ref=state.reference, reg=REG), out)
    emit(
        preparation_root=state.root(),
        census=census(gas),
        file_sha256=sha256(dest.read_bytes()).hexdigest(),
        native=old.native_available(),
        cpu=process_time() - tic,
    )


def run(case: str, version: int, path: Path) -> None:
    from simtheory.contracts.reactive_md import PEROXIDE as new

    check_plan()
    tic = process_time()
    seed = 291230 + int(case == "ignited")
    evaluate = new.forces if version == 7 else law.fast_forces
    record = sha256()
    samples = sha256()
    gas = initial(case, path)
    f = evaluate(gas)
    begin = redraw(gas, f.kick, seed, 0)
    s = sub.Subcycle(8, begin)
    a0 = last = s.numerator(f)
    start_p = begin.momentum()
    state = law.State(s, a0, BAND)
    heat = peak = coast = 0
    recoil = b.ZERO
    cs: list[wc.Counts] = []
    ts: list[int] = []
    common = dict(case=case, version=version, seed=seed, reg=REG)
    emit(
        **common,
        counts=census(begin),
        root=state.root(),
        a0=a0,
        initial_p=start_p,
        centered=replace(begin, p=b.plus(begin.p, f.kick)).root().hex(),
        T0=float(temp(s.numerator(f, True) - f.potential * law.FACTOR)),
    )
    for k in range(1, LENGTH + 1):
        receipt = new.audit_block(state) if version == 7 else old.audit_block(state)
        check(receipt.parent == state.root() and receipt.energies[0] == last, "continuity")
        record.update(bytes.fromhex(receipt.root()))
        coast += receipt.counts.count(1)
        peak = max(peak, max(abs(a + heat - a0) for a in receipt.energies))
        last = receipt.energies[-1]
        state = receipt.state
        end = state.cycle.frame
        check(state.height == k and end.species == gas.species and end.box == gas.box, "identity")
        check(b.plus((end.momentum(),), (recoil,))[0] == start_p, "recoil")
        check(state.reference + heat == a0 and state.band == BAND and 10 * peak <= law.DEN, "corrected band")
        if k % STRIDE == 0:
            f = evaluate(end)
            check(state.cycle.numerator(f) == last, "terminal audit")
            kin = state.cycle.numerator(f, True) - f.potential * law.FACTOR
            ts.append(kin)
            counts = census(end)
            cs.append(counts)
            samples.update(bytes(counts))
            samples.update(law._integer(kin))
            if k % RESET == 0 and k < LENGTH:
                after = redraw(end, f.kick, seed, k)
                s = sub.Subcycle(8, after)
                value = s.numerator(f)
                heat += last - value
                recoil = b.plus((recoil,), b.plus((end.momentum(),), (after.momentum(),), -1))[0]
                check(
                    b.plus((after.momentum(),), (recoil,))[0] == start_p
                    and value + heat == last + a0 - state.reference,
                    "refresh",
                )
                state = law.State(s, a0 - heat, BAND)
                last = value
                record.update(bytes.fromhex(state.root()))
            if k % 256 == 0:
                emit(
                    block=k,
                    cpu=process_time() - tic,
                    counts=counts,
                    peak_num=peak,
                    mean_T=float(temp(sum(ts), len(ts))),
                    trace=record.hexdigest(),
                )
        check(process_time() - tic < 1800, "trajectory CPU")
    check(len(cs) == 128 and len(ts) == 128, "sample count")
    quarters = [list(map(sum, zip(*cs[k : k + 32], strict=True))) for k in range(0, 128, 32)]
    mean = temp(sum(ts), len(ts))
    emit(
        **common,
        complete=True,
        root=state.root(),
        heat_num=heat,
        peak_num=peak,
        recoil=recoil,
        last_num=last,
        coasts=coast,
        trace=record.hexdigest(),
        samples=samples.hexdigest(),
        kin_sum=sum(ts),
        mean_T=float(mean),
        min_T=float(temp(min(ts))),
        max_T=float(temp(max(ts))),
        endpoint=cs[-1],
        quarter_sums=quarters,
        temperature_gate=1350 <= mean <= 1650,
        cpu=process_time() - tic,
    )


def score(paths: list[Path]) -> Row:
    check_plan()
    records: dict[tuple[str, int], Row] = {}
    centered: dict[str, str] = {}
    for path in paths:
        lines = path.read_text().splitlines()
        first, last = json.loads(lines[0]), json.loads(lines[-1])
        case, version = last["case"], last["version"]
        check(last["reg"] == first["reg"] == REG and last["complete"] and (case, version) not in records, "arm")
        check(first["centered"] == centered.setdefault(case, first["centered"]), "unmatched starts")
        check(
            len(last["quarter_sums"]) == 4 and all(wc.balanced(tuple(row), 8192, 4096) for row in last["quarter_sums"]),
            "quarter inventory",
        )
        records[case, version] = last
    check(len(records) == 4, "incomplete")
    b_gate = all(1350 <= temp(r["kin_sum"], 128) <= 1650 and 10 * r["peak_num"] <= law.DEN for r in records.values())
    summary: Row = {}
    for case in ("fresh", "ignited"):
        x, y = (records[case, v]["quarter_sums"] for v in (6, 7))
        sums = [sum(y[t][i] - x[t][i] for t in (2, 3)) for i in range(10)]
        w, h = sums[5:7]
        ok = (abs(w) <= 64 and abs(h) <= 64) if case == "fresh" else (64 <= w <= 640 and -512 <= h <= -64)
        summary[case] = dict(delta64=sums, delta=[v / 64 for v in sums], gate=ok)
    return dict(B=b_gate, P=all(x["gate"] for x in summary.values()), pairs=summary, labels=wc.LABELS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["prepare", "molecules", "fresh", "ignited", "score"])
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--version", type=int, choices=[6, 7])
    ap.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    args = ap.parse_args()
    check_plan()
    if args.mode == "prepare":
        prepare(args.checkpoint)
    elif args.mode == "molecules":
        from simtheory.rm10_minima import measure

        emit(**measure())
    elif args.mode == "score":
        from simtheory.rm10_minima import measure

        results = score(args.files)
        m = measure()["pass"]
        emit(**results, M=m, overall=m and results["B"] and results["P"])
    elif args.version is not None:
        run(args.mode, args.version, args.checkpoint)
    else:
        ap.error("specify --version 6 or 7")


if __name__ == "__main__":
    main()
