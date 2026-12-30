"""RM-11 and RM-13. One process per Ignited trajectory. PYTHONPATH=src:."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from time import process_time

from simtheory import ignited as ref
from simtheory.ignited import BAND, LENGTH, RESET, STRIDE, Row, check, emit, temp
from simtheory import reactive_fast as fast
from simtheory import water_census as wc
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import SYNCHRONIZED as law
from simtheory.contracts.reactive_md import ATCT, TRANSFER
from simtheory.contracts import reactive_subcycle as sub

REG = "669ed1c5046abda84efe6eb18914ff7df4830b106d721f875e98d68c5cea022a"
PLAN = Path("runs/2026-12-29_reactive_md_rm11_REGISTRATION.md")
CHECKPOINT = "43b87b3d5f19e7a257b282bace6cef1dd48180486a0b3ea84761911519e80765"
SEED = 291231
CONTROLS = {
    6: (
        "bf5f51a9b66d5f9f42e7855d16d7cf543752d8edf83ba5e9e7422881c91f71bd",
        "82fbd26afe8f36a42e195da372395e07baad0c4c0c43d158623fb38653e16524",
        "066fa40b425624c7b71c63919488bcf746b0c66da66a0ee356f21712d6ef0f77",
    ),
    7: (
        "8d598e7b447172b99d6481250fe37924d94ca51a4532373bb847b8eee7267f94",
        "c828feaec3649a954541f78a68e1e49f1114b334094aa2d360ce27ba62df1899",
        "badde67a476363c0cb41b4271cbe73bc69f4270fbd8a29efbd35d302cb785d56",
    ),
}
Triple = tuple[int, int, int]


def check_plan() -> None:
    ref.check_plan()
    check(sha256(PLAN.read_bytes()).hexdigest() == REG, "RM-11 registration")


class Observations:
    """Descriptive only. Runs include both censored ends and miss between-sample changes."""

    def __init__(self) -> None:
        self.active: dict[Triple, int] = {}
        self.runs: Counter[int] = Counter()
        self.hist: Counter[int] = Counter()
        self.shell = self.narrow = 0

    def sample(self, gas: b.State, counts: wc.Counts) -> None:
        stencil = fast._Stencil(gas)
        sp = gas.species
        links: list[list[int]] = [[] for _ in sp]
        for i, j in stencil.bonds:
            links[i].append(j)
            links[j].append(i)
        live: dict[Triple, int] = {}
        for h, adj in enumerate(links):
            if sp[h] != b.H or len(adj) != 1:
                continue
            mid = adj[0]
            if sp[mid] != b.O or len(links[mid]) != 2:
                continue
            end = next(x for x in links[mid] if x != h)
            if sp[end] == b.O and len(links[end]) == 1:
                key = (h, mid, end)
                live[key] = self.active.get(key, 0) + 1
        check(len(live) == counts[6], "strict HOO identities")
        self.runs.update(self.active[key] for key in self.active.keys() - live.keys())
        self.active = live
        self.hist[len(live)] += 1
        for _, _, kind, square in stencil.edges:
            if kind == 2 and (160 * b.Q) ** 2 <= 10000 * square < (200 * b.Q) ** 2:
                self.shell += 1
                self.narrow += int((176 * b.Q) ** 2 <= 10000 * square < (182 * b.Q) ** 2)

    def summary(self) -> Row:
        episodes = self.runs + Counter(self.active.values())
        check(sum(k * n for k, n in episodes.items()) == sum(k * n for k, n in self.hist.items()), "episodes")
        return dict(
            hoo_count_hist=dict(self.hist), hoo_run_frames=dict(episodes),
            oo_pair_frames_160_200=self.shell, oo_pair_frames_176_182=self.narrow,
        )


class PairTracker:
    """Require two successive resolved O contacts after seeing strict H2."""

    def __init__(self) -> None:
        self.seen: set[b.Edge] = set()
        self.pending: set[b.Edge] = set()
        self.consumed: dict[b.Edge, int] = {}
        self.entry: set[b.Edge] = set()
        self.strict: set[b.Edge] = set()

    def observe(self, k: int, species: tuple[int, ...], bonds: tuple[b.Edge, ...]) -> None:
        degree = Counter(i for edge in bonds for i in edge)
        self.strict = {
            (i, j) for i, j in bonds
            if species[i] == species[j] == b.H and degree[i] == degree[j] == 1
        }
        if k == 0:
            self.entry = self.strict.copy()
        self.seen |= self.strict
        to_o = {i if species[i] == b.H else j for i, j in bonds if species[i] != species[j]}
        current = {e for e in self.seen.difference(bonds) if e[0] in to_o or e[1] in to_o}
        for e in self.pending & current:
            self.consumed.setdefault(e, k)
        self.pending = current

    def report(self) -> Row:
        return dict(
            exposed=len(self.seen), consumed=len(self.consumed), entry=len(self.entry),
            consumed_at=[[i, j, self.consumed[i, j]] for i, j in sorted(self.consumed)],
            entry_consumed=sorted(self.entry.intersection(self.consumed)),
            strict_again_at_end=sorted(self.strict.intersection(self.consumed)),
        )


RM13 = "d62c144335736bdecf7c37121ed327c371b7271ad48bb695e56f41b0c1f27455"
RM13_PLAN = Path("runs/2026-12-29_rm13_REGISTRATION.md")


def run(path: Path, version: int = 8, paired: bool = False, history: Path | None = None) -> None:
    check_plan()
    check(version in (8, 9) and (version == 8 or paired), "invalid law")
    if paired:
        check(sha256(RM13_PLAN.read_bytes()).hexdigest() == RM13, "RM-13 registration")
    model = ATCT if version == 8 else TRANSFER
    tic = process_time()
    check(sha256(path.read_bytes()).hexdigest() == CHECKPOINT, "wrong checkpoint")
    gas = ref.initial("ignited", path)
    f = model.forces(gas)
    begin = ref.redraw(gas, f.kick, SEED, 0)
    s = sub.Subcycle(8, begin)
    a0 = last = s.numerator(f)
    start_p = begin.momentum()
    state = law.State(s, a0, BAND)
    heat = peak = coast = 0
    recoil = b.ZERO
    cs: list[wc.Counts] = []
    ts: list[int] = []
    record, samples = sha256(), sha256()
    obs = Observations()
    tracker = PairTracker()
    tracker.observe(0, gas.species, f.bonds)
    frames = [(0, f.bonds, 0)]
    common: Row = dict(case="ignited", version=version, seed=SEED, reg=REG if version == 8 else RM13, checkpoint=CHECKPOINT)
    if paired:
        common["rm13"] = RM13
    emit(
        **common, counts=ref.census(begin), root=state.root(), a0=a0, initial_p=start_p,
        centered=replace(begin, p=b.plus(begin.p, f.kick)).root().hex(),
        T0=float(temp(s.numerator(f, True) - f.potential * law.FACTOR)),
    )
    for k in range(1, LENGTH + 1):
        receipt = model.audit_block(state)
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
            f = model.forces(end)
            check(state.cycle.numerator(f) == last, "terminal audit")
            kin = state.cycle.numerator(f, True) - f.potential * law.FACTOR
            ts.append(kin)
            counts = ref.census(end)
            tracker.observe(k, end.species, f.bonds)
            check(len(tracker.strict) == counts[2], "strict H2 identities")
            frames.append((k, f.bonds, kin))
            cs.append(counts)
            obs.sample(end, counts)
            samples.update(bytes(counts))
            samples.update(law._integer(kin))
            if k % RESET == 0 and k < LENGTH:
                after = ref.redraw(end, f.kick, SEED, k)
                s = sub.Subcycle(8, after)
                value = s.numerator(f)
                heat += last - value
                recoil = b.plus((recoil,), b.plus((end.momentum(),), (after.momentum(),), -1))[0]
                check(
                    b.plus((after.momentum(),), (recoil,))[0] == start_p
                    and value + heat == last + a0 - state.reference, "refresh",
                )
                state = law.State(s, a0 - heat, BAND)
                last = value
                record.update(bytes.fromhex(state.root()))
            if k % 256 == 0:
                emit(
                    block=k, root=state.root(), samples=samples.hexdigest(), cpu=process_time() - tic, counts=counts, peak_num=peak,
                    mean_T=float(temp(sum(ts), len(ts))), trace=record.hexdigest(),
                )
        check(process_time() - tic < 3000, "trajectory CPU")
    check(len(cs) == 128 and len(ts) == 128, "sample count")
    quarters = [list(map(sum, zip(*cs[k : k + 32], strict=True))) for k in range(0, 128, 32)]
    if history is not None:
        data = (json.dumps(frames, separators=(",", ":")) + "\n").encode("ascii")
        with history.open("xb") as out:
            out.write(data)
        common["history_sha256"] = sha256(data).hexdigest()
    mean = temp(sum(ts), len(ts))
    emit(
        **common, complete=True, root=state.root(), heat_num=heat, peak_num=peak, recoil=recoil,
        last_num=last, coasts=coast, trace=record.hexdigest(), samples=samples.hexdigest(),
        kin_sum=sum(ts), mean_T=float(mean), min_T=float(temp(min(ts))), max_T=float(temp(max(ts))),
        endpoint=cs[-1], quarter_sums=quarters, temperature_gate=1350 <= mean <= 1650,
        pairs=tracker.report(), diagnostics=obs.summary(), cpu=process_time() - tic,
    )


def score(arm6: Path, arm7: Path, arm8: Path, isolated: Path, paths: Path) -> Row:
    """Score the local run logs. Reproduce from genesis to authenticate trajectory data."""
    check_plan()
    cal = json.loads(isolated.read_bytes())
    fine = json.loads(paths.read_bytes())["8"]["fine"]
    barriers = [fine[key]["barrier_u"] for key in ("capture", "branch", "transfer")]
    r = all(type(z) is int and 0 <= 10 * z <= b.U for z in barriers)
    centered: set[str] = set()
    late: dict[int, list[int]] = {}
    admitted: dict[int, bool] = {}
    replay: dict[int, bool] = {}
    for version, path in enumerate((arm6, arm7, arm8), 6):
        lines = [json.loads(line) for line in path.read_text().splitlines()]
        first, last = lines[0], lines[-1]
        reg = REG if version == 8 else ref.REG
        for item in (first, last):
            check((item["case"], item["version"], item["reg"], item["seed"]) == ("ignited", version, reg, SEED), "arm")
        check(last["complete"] is True and wc.balanced(tuple(last["endpoint"]), 256, 128), "incomplete")
        check([x["block"] for x in lines[1:-1]] == list(range(256, LENGTH + 1, 256)), "progress")
        check(lines[-2]["trace"] == last["trace"] and lines[-2]["counts"] == last["endpoint"], "terminal log")
        centered.add(first["centered"])
        if version in CONTROLS:
            replay[version] = (last["root"], last["trace"], last["samples"]) == CONTROLS[version]
        else:
            check(first["checkpoint"] == last["checkpoint"] == CHECKPOINT, "checkpoint")
        q = last["quarter_sums"]
        check(len(q) == 4 and all(wc.balanced(tuple(row), 8192, 4096) for row in q), "quarter inventory")
        late[version] = [a + c for a, c in zip(q[2], q[3], strict=True)]
        check(all(type(last[k]) is int for k in ("peak_num", "kin_sum", "heat_num", "last_num")), "accounts")
        admitted[version] = (
            1350 <= temp(last["kin_sum"], 128) <= 1650
            and 0 <= abs(last["last_num"] + last["heat_num"] - first["a0"]) <= last["peak_num"]
            and 10 * last["peak_num"] <= law.DEN
        )
    water = late[8][5] >= late[6][5]
    hoo = late[8][6] < 192
    matched = len(centered) == 1 and late[6][5] == 437
    gates = dict(
        M=cal["M"] is True, C=cal["C"] is True, R=r,
        B=matched and all(admitted.values()) and all(replay.values()), P=water and hoo,
    )
    return dict(
        **gates, overall=all(gates.values()), matched=matched, admitted=admitted, replay=replay,
        water=water, hoo=hoo, late_sums=late, labels=wc.LABELS,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    modes = ap.add_subparsers(dest="mode", required=True)
    modes.add_parser("ignited").add_argument("--checkpoint", type=Path, default=Path("common.json"))
    paired = modes.add_parser("rm13")
    paired.add_argument("version", type=int, choices=[8, 9])
    paired.add_argument("--history", type=Path)
    paired.add_argument("--checkpoint", type=Path, default=Path("common.json"))
    modes.add_parser("score").add_argument("files", nargs=5, type=Path)
    args = ap.parse_args()
    if args.mode == "ignited":
        run(args.checkpoint)
    elif args.mode == "rm13":
        run(args.checkpoint, args.version, True, args.history)
    else:
        emit(**score(*args.files))


if __name__ == "__main__":
    main()
