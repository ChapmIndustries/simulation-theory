"""KC paired loopback experiment. See runs/2026-12-28_spot_crossover_REGISTRATION.md.

From repo root, with PYTHONPATH=src:. and an unmodified base checkout:
python -m experiments.spot_crossover --baseline ../base/src/simtheory/em_spot.py
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import random
import secrets
import socket
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
from time import perf_counter_ns as wall
from time import process_time_ns as cpu
from types import ModuleType
from typing import Any, BinaryIO

from experiments import replica_runner as rr
from experiments.replica_runner import frame, receive, require
from simtheory import em_spot as kc

PLAN = rr.ROOT / "runs/2026-12-28_spot_crossover_REGISTRATION.md"
PIN = "ea327543396e89471cd2d87c43f3c1cca8fa3d435a7db5aa916f77244daa7c3a"
BASE = "35a754e9939d6ec3dfeaaadad82f5009ee029f97f224347f44b6e8a93a1b0d4c"
FORECAST = {
    32: (.0140, .0430, .1450, .4400),
    64: (.0039, .0120, .0410, .1400),
    128: (.0011, .0033, .0115, .0400),
    256: (.0003, .0009, .0032, .0110),
}
ROOTS = {
    32: ("f27051fd01d2d30d0250021a37b9c4ff6aac5ff0965f9837d92f20cb85947dfe",
         "a8f8f9cd32a9fb32e0de9343d6743146dda12c11ba7ece87beabaf1b2051756f"),
    64: ("4535681dff16b3a6e721986eb3a53913a26dfcc4e230f1ebbe278173fda04302",
         "4eeacec586953ee69cd0489ed7e37f78fd9283c1418bd21dc0a445473815e4c7"),
}
KS = (1, 4, 16, 64)
# Zero is full. Negative labels denote the original JC, positive the optimized KC.
ARMS = (0, -1, -4, -16, -64, *KS)
BLOCKS = 32
Wire = tuple[socket.socket, BinaryIO]


def check_plan() -> None:
    rr.check_plan()
    rr.check_spot_plan()
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "KC registration changed")


def orders(side: int) -> list[list[int]]:
    """Reconstruct the public schedule without taking commands from the peer."""
    rng = random.Random(20261228)
    for s in FORECAST:
        rows = [rng.sample(ARMS, len(ARMS)) for _ in range(BLOCKS)]
        if s == side:
            return rows
    raise ValueError("unregistered side")


class Profile:
    """Charge elapsed process CPU to the phase just completed."""

    def start(self) -> None:
        self.ns = dict(parse=0, hashing=0, cone=0, overhead=0)
        self.last = cpu()

    def cut(self, label: str) -> None:
        end = cpu()
        self.ns[label] += end - self.last
        self.last = end


def reference(path: Path, profile: Profile | None = None) -> ModuleType:
    """Load only the exact registered historical bytes, outside the live protocol."""
    data = path.read_bytes()
    require(sha256(data).hexdigest() == BASE, "wrong JC source")
    name = "simtheory._kc_jc" + ("_profile" if profile else "")
    mod = ModuleType(name)
    mod.__package__ = "simtheory"
    source = data.decode()
    if profile:
        # Separate copy for diagnostics. No clock in an individual hash call.
        mod.__dict__["cut"] = profile.cut
        for anchor, label in (
            ("    region = footprint(s, indices)", "overhead"),
            ("    level = {i: _leaf", "parse"),
            ("    for parents, siblings in _layers", "hashing"),
            ("        level = {p: _node", "parse"),
            ("    return {i: OWNER.unpack", "hashing"),
            ("    cp = Checkpoint", "parse"),
        ):
            require(source.count(anchor) == 1, "ambiguous instrumentation")
            pad = anchor[:len(anchor) - len(anchor.lstrip())]
            source = source.replace(anchor, f'{pad}cut("{label}")\n' + anchor)
        # Finish each internal layer before advancing the topology generator.
        stmt = " for p in parents}\n"
        require(source.count(stmt) == 1, "ambiguous internal layer")
        source = source.replace(stmt, stmt + '        cut("hashing")\n')
        # The last iterator stop goes to parsing, then time the root wrapper.
        source = source.replace("    if _root(", '    cut("parse")\n    if _root(')
    sys.modules[name] = mod
    exec(compile(source, str(path), "exec"), mod.__dict__)
    mod.SIDES, mod.MAX_K = kc.SIDES, kc.MAX_K
    return mod


def draw(api: ModuleType, parent: Any, commit: bytes, k: int) -> tuple[Any, kc.Indices, bytes]:
    child = api.decode(parent, commit)
    nonce = secrets.token_bytes(32)
    return child, api.sample(child, k, nonce), frame(b"C" + nonce)


def decision(api: ModuleType, parent: Any, child: Any, ids: kc.Indices, proof: bytes) -> bytes:
    if not api.verify(parent, child, ids, proof):
        raise ValueError("clean transition rejected")
    return frame(b"A" + child.hash())


def full_worker(side: int, sock: socket.socket, stream: BinaryIO) -> tuple[bytes, list]:
    peer = rr.Replica("em", side)
    sock.sendall(frame(b"G" + peer.tip.encode()))
    times = []
    for _ in range(BLOCKS):
        proposal = receive(stream)
        start, c = wall(), cpu()
        reply = peer.decide(proposal)
        elapsed, work = wall() - start, cpu() - c
        require(reply == rr.receipt(peer.tip), "full rejection")
        sock.sendall(frame(reply))
        times.append([elapsed, work])
    require(peer.tip.height == BLOCKS, "full height")
    return rr.receipt(peer.tip), times


def sample_worker(side: int, sock: socket.socket, stream: BinaryIO, path: Path) -> tuple[bytes, list]:
    profile = Profile()
    jc, instrumented = reference(path), reference(path, profile)
    anchor = kc.genesis(kc.Tree(rr.start("em", side).world))
    sock.sendall(frame(b"G" + anchor.encode()))
    tips = dict.fromkeys(ARMS[1:], anchor)
    rows = []
    diagnostics = []
    for order in orders(side):
        times = {}
        for a in order:
            if not a:
                continue
            api = jc if a < 0 else kc
            parent = tips[a]
            commit = receive(stream)
            start, c = wall(), cpu()
            child, ids, challenge = draw(api, parent, commit, abs(a))
            elapsed, work = wall() - start, cpu() - c
            first_cpu = work
            sock.sendall(challenge)
            proof = receive(stream)
            start, c = wall(), cpu()
            reply = decision(api, parent, child, ids, proof)
            tips[a] = child
            elapsed += wall() - start
            work += cpu() - c
            sock.sendall(reply)
            times[a] = [elapsed, work]
            if a < 0:
                diagnostics.append((parent, child, ids, proof, reply, first_cpu, times[a]))
        require(len({t.encode() for t in tips.values()}) == 1, "sampled arms diverged")
        rows.append(times)
    require(tips[1].height == BLOCKS, "sampled height")
    for parent, child, ids, proof, reply, first_cpu, entry in diagnostics:
        # Same proof, already-drawn nonce. Charge actual first window
        # plus decision framing to overhead, no second live challenge.
        profile.start()
        ok = instrumented.verify(parent, child, ids, proof)
        profile.cut("cone")
        diagnostic = frame(b"A" + child.hash())
        profile.cut("overhead")
        require(ok and diagnostic == reply, "profile diverged")
        profile.ns["overhead"] += first_cpu
        entry.extend(profile.ns.values())
    return tips[1].hash(), rows


def worker(port: int, side: int, path: Path, full: bool) -> None:
    with socket.create_connection((rr.HOST, port), timeout=rr.TIMEOUT) as sock, sock.makefile("rb") as stream:
        if full:
            end, times = full_worker(side, sock, stream)
        else:
            end, times = sample_worker(side, sock, stream, path)
        require(receive(stream) == b"S" and not stream.read(1), "bad stop")
        sock.sendall(frame(b"D" + end) + frame(json.dumps(times).encode()))
        sock.shutdown(socket.SHUT_WR)


@contextmanager
def connection(side: int, path: Path, full: bool) -> Iterator[Wire]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((rr.HOST, 0))
        server.listen(1)
        server.settimeout(rr.TIMEOUT)
        cmd = [sys.executable, "-m", "experiments.spot_crossover", "--baseline", str(path),
               "--worker", str(server.getsockname()[1]), str(side), str(int(full))]
        with subprocess.Popen(cmd) as proc:
            try:
                conn, _ = server.accept()
                with conn, conn.makefile("rb") as stream:
                    conn.settimeout(rr.TIMEOUT)
                    print(json.dumps(dict(side=side, full=full, pid=proc.pid)), flush=True)
                    yield conn, stream
                require(proc.wait(timeout=rr.TIMEOUT) == 0, "child failed")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()


def finish(wire: Wire, end: bytes) -> list:
    sock, stream = wire
    sock.sendall(frame(b"S"))
    sock.shutdown(socket.SHUT_WR)
    require(receive(stream) == b"D" + end, "wrong final receipt")
    times = json.loads(receive(stream))
    require(len(times) == BLOCKS and not stream.read(1), "bad timing trailer")
    return times

def exchange(a: int, wire: Wire, before: kc.Tree, new: kc.Tree, child: kc.Tip,
             proposal: bytes, expected: bytes) -> list[Any]:
    sock, stream = wire
    start = wall()
    request = frame(child.encode() if a else proposal)
    sock.sendall(request)
    sent, received, serve, nonce = len(request), 0, 0, b""
    if a:
        challenge = receive(stream)
        mark = wall()
        require(len(challenge) == 33 and challenge[:1] == b"C", "bad challenge")
        nonce = challenge[1:]
        ids = kc.sample(child, abs(a), nonce)
        response = frame(kc.openings(before, new, ids))
        serve = wall() - mark
        sock.sendall(response)
        sent += len(response)
        received += 4 + len(challenge)
    answer = receive(stream)
    elapsed = wall() - start
    require(answer == expected, "wrong receipt")
    return [elapsed, sent, received + 4 + len(answer), serve, nonce.hex()]


def run_side(side: int, path: Path) -> list[dict[int, list]]:
    chain = rr.start("em", side)
    before = kc.Tree(chain.world)
    parent = kc.genesis(before)
    image = rr.snapshot(chain.world)
    with connection(side, path, True) as full, connection(side, path, False) as sampled:
        require(receive(full[1]) == b"G" + chain.blocks[0].encode(), "flat genesis")
        require(receive(sampled[1]) == b"G" + parent.encode(), "sampled genesis")
        for h, order in enumerate(orders(side), 1):
            mark = wall()
            block = chain.advance()
            advance = wall() - mark
            mark = wall()
            new_image = rr.snapshot(chain.world)
            proposal = b"B" + block.encode() + rr.delta(image, new_image)
            delta = wall() - mark
            image = new_image
            costs = {}
            trees = {}
            for cached in (bool(h % 2), not h % 2):
                mark = wall()
                tree = kc.Tree(chain.world, before if cached else None)
                costs[cached] = wall() - mark
                trees[cached] = tree
            old_style, new = trees[False], trees[True]
            require(new.owners == old_style.owners and new.levels == old_style.levels
                    and new.root == old_style.root, "incremental drift")
            child = kc.successor(parent, new)
            require(block.height == child.height == h, "wrong height")
            data = {}
            for a in order:
                wire = sampled if a else full
                expected = b"A" + child.hash() if a else rr.receipt(block)
                data[a] = exchange(a, wire, before, new, child, proposal, expected)
            print(json.dumps(dict(side=side, height=h, order=order, advance=advance, delta=delta,
                                  rebuild=costs[False], incremental=costs[True], changed=new.changed,
                                  rehashed=new.rehashed, network=data), separators=(",", ":")), flush=True)
            before, parent = new, child
        flat_times = finish(full, rr.receipt(block))
        sampled_times = finish(sampled, parent.hash())
    roots = (block.state_root.hex(), parent.root.hex())
    require(side not in ROOTS or roots == ROOTS[side], "historical root mismatch")
    print(json.dumps(dict(side=side, roots=roots)), flush=True)
    rows = []
    for h, (flat, samples) in enumerate(zip(flat_times, sampled_times, strict=True), 1):
        row = {int(a): v for a, v in samples.items()}
        row[0] = flat
        require(set(row) == set(ARMS) and all(len(v) == (6 if a < 0 else 2)
                and min(v) > 0 for a, v in row.items()), "incomplete clocks")
        print(json.dumps(dict(side=side, height=h, timings=row), separators=(",", ":")), flush=True)
        rows.append(row)
    return rows


def score(side: int, rows: list[dict[int, list]]) -> list[dict]:
    require(len(rows) == BLOCKS, "missing heights")
    scores = []
    for k, prediction in zip(KS, FORECAST[side], strict=True):
        ratio = median(r[k][0] / r[0][0] for r in rows)
        faster = median(r[k][0] / r[-k][0] for r in rows)
        cell = dict(side=side, k=k, prediction=prediction, ratio=ratio, kc_jc=faster,
                    band=prediction / 2 <= ratio <= prediction * 2,
                    cheap=ratio < 1, crossing=k != 16 or (ratio <= .1) == (side >= 64),
                    wins=sum(r[k][0] < r[0][0] for r in rows),
                    jc_wins=sum(r[k][0] < r[-k][0] for r in rows),
                    totals=[sum(r[k][i] for r in rows) / sum(r[0][i] for r in rows) for i in (0, 1)],
                    median_ms=[[median(r[a][i] for r in rows) / 1e6 for i in (0, 1)] for a in (0, -k, k)],
                    jc_profile_mean_us=[mean(r[-k][i] for r in rows) / 1000 for i in range(2, 6)])
        scores.append(cell)
    return scores


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--worker", nargs=3, type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    check_plan()
    if args.worker:
        port, side, full = args.worker
        worker(port, side, args.baseline, bool(full))
        return
    reference(args.baseline, Profile())  # validate the pin and phase anchors before starting
    print(json.dumps(dict(plan=PIN, baseline=BASE, host=platform.platform(),
                          python=platform.python_version(), pid=os.getpid())), flush=True)
    cells = []
    for side in FORECAST:
        for result in score(side, run_side(side, args.baseline)):
            print(json.dumps(result), flush=True)
            cells.append(result)
    improved = sum(t["k"] == 16 and t["kc_jc"] < 1 for t in cells)
    passed = improved >= 3 and all(t["band"] and t["cheap"] and t["crossing"] for t in cells)
    print(json.dumps(dict(timing_pass=passed, improved_sides=improved)), flush=True)


if __name__ == "__main__":
    main()
