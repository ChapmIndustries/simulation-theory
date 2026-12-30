"""Two-process full or sampled verification. From the repository root, with PYTHONPATH=src:.

python -m experiments.replica_runner --sweep NEW_DIR
python -m experiments.replica_runner --replay NEW_DIR/*.rr
python -m experiments.replica_runner --law em --size 16 --blocks 3 --fault reorder --output demo.rr
python -m experiments.replica_runner --sample 16 --size 64 --blocks 32
python -m experiments.replica_runner --spot-trials --size 32
python -m experiments.replica_runner --spot-timing

The caller produces. A new interpreter verifies from its own genesis. Only
the existing XB-9 ledger needs NumPy. Protocol and runner use the stdlib.
"""

from __future__ import annotations

import argparse
import io
import json
import os
import secrets
import socket
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns
from typing import Any, BinaryIO

from simtheory import em_ledger, ledger
from simtheory import em_spot as spot
from simtheory import spot_trials as trials

from simtheory.replica_core import (  # noqa: F401  (re-exported for tests and CLI)
    ROOT,
    SPOT_PLAN,
    SPOT_PIN,
    PLAN,
    PIN,
    LAWS,
    FAULTS,
    ANCHORS,
    TIP,
    HOST,
    TIMEOUT,
    MAX_FRAME,
    LENGTH,
    HEADER,
    META,
    TIMING,
    require,
    Job,
    start,
    snapshot,
    xor_bytes,
    delta,
    restore,
    frame,
    read_exact,
    receive,
    header,
    receipt,
    Replica,
    check_plan,
    check_spot_plan,
)


def worker(port: int, law: str, size: int) -> None:
    with socket.create_connection((HOST, port), timeout=TIMEOUT) as sock, sock.makefile("rb") as stream:
        peer = Replica(law, size)
        sock.sendall(frame(b"G" + peer.tip.encode()))
        verify_ns = 0
        while (proposal := receive(stream)) != b"S":
            begin = perf_counter_ns()
            reply = peer.decide(proposal)
            verify_ns += perf_counter_ns() - begin
            sock.sendall(frame(reply))
        # The timing trailer is diagnostic only and never enters a transcript.
        sock.sendall(frame(b"D" + receipt(peer.tip)) + TIMING.pack(verify_ns))
        sock.shutdown(socket.SHUT_WR)
        require(stream.read(1) == b"", "data after stop")


@dataclass(frozen=True)
class Result:
    job: Job
    root: str
    rejected: str
    producer_pid: int
    replica_pid: int
    wall_ns: int
    produce_ns: int
    verify_ns: int
    sent: int
    received: int

    def summary(self) -> dict[str, Any]:
        count = self.job.blocks
        return dict(
            asdict(self),
            blocks_s=round(count * 1e9 / self.wall_ns, 4),
            bytes_block=self.sent / count,
            reply_bytes_block=self.received / count,
            produce_ms=round(self.produce_ns / count / 1e6, 4),
            verify_ms=round(self.verify_ns / count / 1e6, 4),
            ratio=round(self.verify_ns / self.produce_ns, 4),
        )


def exchange(job: Job, chain: Any, child_pid: int, sock: socket.socket, stream: BinaryIO) -> tuple[Result, bytes]:
    tip = chain.blocks[0]
    image = snapshot(chain.world)
    hello = receive(stream)
    require(hello == b"G" + tip.encode(), "genesis mismatch")
    record = bytearray(job.prefix() + frame(hello))
    sent = received = produce_ns = 0
    rejected = ""
    # One pending block normally, two for the true 3-before-2 case.
    pending: dict[int, tuple[ledger.Block, bytes, bytes]] = {}
    begin = perf_counter_ns()
    for height, reason in job.schedule():
        mark = perf_counter_ns()
        while chain.blocks[-1].height < height:
            block = chain.advance()
            new = snapshot(chain.world)
            pending[block.height] = (block, image, new)
            image = new
        block, before, after = pending[height]
        proposal = b"B" + block.encode() + delta(before, after, corrupt=reason == b"delta mismatch")
        request = frame(proposal)
        produce_ns += perf_counter_ns() - mark
        sock.sendall(request)
        reply = receive(stream)
        expected = receipt(tip if reason else block, reason)
        require(reply == expected, f"wrong reply for height {height}: {reply.hex()}")
        if reason:
            rejected = reason.decode("ascii")
        else:
            tip = block
            del pending[height]
        end = perf_counter_ns()
        sent += len(request)
        received += LENGTH.size + len(reply)
        record.extend(request)
        record.extend(frame(reply))
    job.check_tip(tip)
    sock.sendall(frame(b"S"))
    sock.shutdown(socket.SHUT_WR)
    bye = receive(stream)
    require(bye == b"D" + receipt(tip), "bad stop acknowledgement")
    (verify_ns,) = TIMING.unpack(read_exact(stream, TIMING.size))
    require(stream.read(1) == b"", "trailing response")
    record.extend(frame(b"S") + frame(bye))
    result = Result(
        job, tip.state_root.hex(), rejected, os.getpid(), child_pid, end - begin, produce_ns, verify_ns, sent, received
    )
    return result, bytes(record) + sha256(record).digest()


@contextmanager
def connection(options: list[str]) -> Iterator[tuple[int, socket.socket, BinaryIO]]:
    """One child per session. The control plane fixes the mode at both ends."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind((HOST, 0))
        listener.listen(1)
        listener.settimeout(TIMEOUT)
        args = [
            sys.executable,
            str(Path(__file__).resolve()),
            "--replica",
            str(listener.getsockname()[1]),
            *options,
        ]
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join([str(ROOT / "src"), *sys.path])
        with subprocess.Popen(args, env=env) as child:
            try:
                conn, _ = listener.accept()
                with conn, conn.makefile("rb") as stream:
                    conn.settimeout(TIMEOUT)
                    yield child.pid, conn, stream
                require(child.wait(timeout=TIMEOUT) == 0, "replica failed")
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()


def run(job: Job) -> tuple[Result, bytes]:
    check_plan()
    chain = start(job.law, job.size)
    with connection(["--law", job.law, "--size", str(job.size)]) as (pid, sock, stream):
        return exchange(job, chain, pid, sock, stream)


def replay(data: bytes) -> tuple[Job, str]:
    """Recompute the entire exchange. The checksum is not a trust anchor."""
    check_plan()
    require(len(data) >= META.size + 32 and sha256(data[:-32]).digest() == data[-32:], "bad transcript checksum")
    stream = io.BytesIO(data[:-32])
    magic, law, n, count, fault = META.unpack(read_exact(stream, META.size))
    require(magic == b"RR01" and law < len(LAWS) and fault < len(FAULTS), "unknown transcript")
    job = Job(LAWS[law], n, count, FAULTS[fault])
    peer = Replica(job.law, n)
    require(receive(stream) == b"G" + peer.tip.encode(), "genesis mismatch")
    retry: tuple[int, bytes] | None = None
    for height, reason in job.schedule():
        request, reply = receive(stream), receive(stream)
        require(header(request).height == height, "unexpected proposal height")
        expected = peer.decide(request)
        require(reply == expected == receipt(peer.tip, reason), "decision mismatch")
        if reason:
            retry = height, request
        elif retry and retry[0] == height:
            # A fault must be the specified mutation of an authentic proposal.
            if job.fault == "reorder":
                require(request == retry[1], "different reordered block")
            else:
                cut = 1 + HEADER.size
                bad = retry[1]
                require(request[:cut] == bad[:cut], "changed fault header")
                # At equal size, XOR with zero recovers the raw difference.
                good_diff = restore(b"", request[cut:], len(peer.image))
                bad_diff = restore(b"", bad[cut:], len(peer.image))
                require(bad_diff == good_diff[:-1] + bytes([good_diff[-1] ^ 1]), "different corruption")
            retry = None
    require(retry is None and receive(stream) == b"S", "missing stop")
    require(receive(stream) == b"D" + receipt(peer.tip) and stream.read(1) == b"", "bad transcript end")
    job.check_tip(peer.tip)
    return job, peer.tip.state_root.hex()


def save(job: Job, path: Path) -> Result:
    with path.open("xb") as file:
        result, data = run(job)
        file.write(data)
    print(json.dumps(dict(result.summary(), file=path.name, sha256=sha256(data).hexdigest())), flush=True)
    return result


def sweep(directory: Path) -> None:
    directory.mkdir()
    for law in LAWS:
        for n in ANCHORS:
            save(Job(law, n), directory / f"{law}-{n}.rr")
    for law in LAWS:
        a, b = (save(Job(law, 16, 3, fault), directory / f"{law}-{fault}.rr") for fault in FAULTS[1:])
        require(a.root == b.root, "recovery roots differ")


def spot_worker(port: int, job: trials.Session) -> None:
    """No sender-selected indices, checkpoint, branch policy or second attempt."""
    check_spot_plan()
    tip = spot.genesis(spot.Tree(start("em", job.side).world))
    key = b"" if job.k is not None else (job.repeat_key or secrets.token_bytes(32))
    serial = verify_ns = 0
    with socket.create_connection((HOST, port), timeout=TIMEOUT) as sock, sock.makefile("rb") as stream:
        sock.sendall(frame(b"G" + tip.encode()))
        for _ in range(job.blocks):
            for m, k in job.rows():
                commit = receive(stream)
                mark = perf_counter_ns()
                try:
                    child = spot.decode(tip, commit)
                    nonce = trials.trial_nonce(key, serial) if key else secrets.token_bytes(32)
                    indices = spot.sample(child, k, nonce)
                    challenge = frame(b"C" + nonce)
                    serial += 1
                    verify_ns += perf_counter_ns() - mark
                    sock.sendall(challenge)
                    proof = receive(stream)
                    mark = perf_counter_ns()
                    valid = spot.verify(tip, child, indices, proof)
                except (ValueError, OverflowError):
                    sock.sendall(frame(b"R" + tip.hash()))
                    return
                # Fault trials are disposable forks even when locally consistent.
                if not m and valid:
                    tip = child
                reply = frame((b"A" if valid else b"M") + tip.hash())
                verify_ns += perf_counter_ns() - mark
                sock.sendall(reply)
                if not m and not valid:
                    return
        require(receive(stream) == b"S" and not stream.read(1), "bad stop")
        sock.sendall(frame(b"D" + tip.hash() + TIMING.pack(verify_ns) + key))
        sock.shutdown(socket.SHUT_WR)


def spot_exchange(
    job: trials.Session, chain: em_ledger.Chain, pid: int, sock: socket.socket, stream: BinaryIO
) -> dict[str, Any]:
    before = spot.Tree(chain.world)
    tip = spot.genesis(before)
    require(receive(stream) == b"G" + tip.encode(), "spot genesis mismatch")
    produce_ns = sent = received = 0
    schedule = job.rows()
    detected = [0] * len(schedule)
    transcript = sha256()
    nonces = []
    begin = perf_counter_ns()
    for _ in range(job.blocks):
        mark = perf_counter_ns()
        flat = chain.advance()
        clean = spot.Tree(chain.world, before)
        produce_ns += perf_counter_ns() - mark
        for row, (m, k) in enumerate(schedule):
            mark = perf_counter_ns()
            errors: set[int] = set()
            after = clean
            if m:
                fork, errors = trials.corrupt(chain.world, row, m)
                after = spot.Tree(fork, clean)
                require(after.root != clean.root and len(errors) == m, "fault construction")
            child = spot.successor(tip, after)
            commit = frame(child.encode())
            produce_ns += perf_counter_ns() - mark
            sock.sendall(commit)
            challenge = receive(stream)
            mark = perf_counter_ns()
            require(len(challenge) == 33 and challenge[:1] == b"C", "bad challenge")
            nonce = challenge[1:]
            indices = spot.sample(child, k, nonce)
            proof = frame(spot.openings(before, after, indices))
            produce_ns += perf_counter_ns() - mark
            sock.sendall(proof)
            answer = receive(stream)
            hit = not errors.isdisjoint(indices)
            expected = tip if m else child
            require(answer == (b"M" if hit else b"A") + expected.hash(), "wrong decision or tip")
            detected[row] += int(answer[:1] == b"M")
            tip = expected
            sent += len(commit) + len(proof)
            received += 2 * LENGTH.size + len(challenge) + len(answer)
            if job.k is None:
                nonces.append(nonce)
                transcript.update(commit + frame(challenge) + proof + frame(answer))
        before = clean
    wall_ns = perf_counter_ns() - begin
    sock.sendall(frame(b"S"))
    sock.shutdown(socket.SHUT_WR)
    bye = receive(stream)
    require(len(bye) == 41 + (32 if job.k is None else 0) and bye[:33] == b"D" + tip.hash(), "bad tip")
    require(not stream.read(1) and tip.height == job.blocks, "incomplete exchange")
    verify_ns, = TIMING.unpack_from(bye, 33)
    common = dict(side=job.side, blocks=job.blocks, producer_pid=os.getpid(), replica_pid=pid,
                  root=tip.root.hex(), flat=flat.state_root.hex())
    if job.k is not None:
        return dict(common, k=job.k, produce_ns=produce_ns, verify_ns=verify_ns, wall_ns=wall_ns,
                    sent=sent, received=received, ratio=verify_ns / produce_ns)
    key = bye[41:]
    require(job.repeat_key is None or key == job.repeat_key, "wrong repeat key")
    require(all(trials.trial_nonce(key, i) == v for i, v in enumerate(nonces)), "nonce stream mismatch")
    rows = []
    for row, (m, k) in enumerate(schedule[:-1]):
        p = trials.probability(job.side**2, m, k)
        lo, hi = trials.band(job.blocks, p)
        d = detected[row]
        rows.append(dict(m=m, k=k, p=float(p), hits=d, rate=d / job.blocks, lo=lo, hi=hi, inside=lo <= d <= hi))
    return dict(common, rows=rows, trial_key=key.hex(), repeat=job.repeat_key is not None,
                transcript_sha256=transcript.hexdigest(), proposals=len(nonces),
                all_inside=all(r["inside"] for r in rows))


def run_spot(job: trials.Session) -> dict[str, Any]:
    check_spot_plan()
    chain = start("em", job.side)
    options = ["--size", str(job.side), "--blocks", str(job.blocks)]
    options += ["--spot-trials"] if job.k is None else ["--sample", str(job.k)]
    if job.repeat_key is not None:
        options += ["--trial-key", job.repeat_key.hex()]
    with connection(options) as (pid, sock, stream):
        return spot_exchange(job, chain, pid, sock, stream)


def spot_timing() -> None:
    check_spot_plan()
    passed = True
    for side in (32, 64):
        full, _ = run(Job("em", side))
        print(json.dumps(full.summary()), flush=True)
        roots = set()
        times = []
        for k in range(1, 17):  # JC's original sweep stays fixed.
            result = run_spot(trials.Session(side, 32, k))
            require(result["flat"] == full.root, "different full trajectory tip")
            roots.add(result["root"])
            times.append(result["verify_ns"])
            result["relative_to_full"] = times[-1] / full.verify_ns
            print(json.dumps(result), flush=True)
        require(len(roots) == 1, "sampled roots disagree")
        passed &= max(times) < full.verify_ns and times[0] < times[-1]
    print(json.dumps({"cost_pass": passed}), flush=True)



def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sweep", type=Path)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--replay", nargs="+", type=Path)
    mode.add_argument("--sample", type=int, help="JC01 live EM checks, k=1..64 (1..16 at side 16)")
    mode.add_argument("--spot-trials", action="store_true", help="EM forks, default 500 heights")
    mode.add_argument("--spot-timing", action="store_true", help="registered full and sampled sweep")
    mode.add_argument("--sampled-challenge", choices=("detection", "cost"),
                      help="LC fixed EM challenge-window trials or process-CPU sweep")
    parser.add_argument("--trial-key", help="repeat disclosed trial stream, never for live mode")
    parser.add_argument("--replica", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--law", choices=LAWS)
    parser.add_argument("--size", type=int, choices=spot.SIDES, default=16)
    parser.add_argument("--blocks", type=int)
    parser.add_argument("--fault", choices=FAULTS, default="none")
    args = parser.parse_args()
    if args.sampled_challenge is not None:
        if (args.trial_key is not None or args.replica is not None or args.law is not None
                or args.size != 16 or args.blocks is not None or args.fault != "none"):
            parser.error("--sampled-challenge has a fixed EM plan")
        from simtheory.challenge_bench import run

        run(args.sampled_challenge)
        return
    check_plan()
    if args.trial_key is not None and not args.spot_trials:
        parser.error("--trial-key is only for reproducing --spot-trials")
    if args.sample is not None or args.spot_trials or args.spot_timing:
        if args.law == "radiate" or args.fault != "none":
            parser.error("sampled mode supports EM only, use --spot-trials to inject faults")
        if args.spot_timing:
            if args.replica is not None or args.blocks is not None:
                parser.error("--spot-timing has a fixed plan")
            spot_timing()
            return
        count = args.blocks if args.blocks is not None else (500 if args.spot_trials else 32)
        key = bytes.fromhex(args.trial_key) if args.trial_key is not None else None
        job = trials.Session(args.size, count, args.sample, key)
        if args.replica is not None:
            spot_worker(args.replica, job)
        else:
            print(json.dumps(run_spot(job)), flush=True)
        return
    if args.size not in ANCHORS:
        parser.error("large sides require sampled EM mode")
    args.law = args.law or "radiate"
    args.blocks = 32 if args.blocks is None else args.blocks
    if args.replica is not None:
        worker(args.replica, args.law, args.size)
    elif args.replay:
        for path in args.replay:
            data = path.read_bytes()
            replayed, root = replay(data)
            print("replayed", path.name, replayed, root, sha256(data).hexdigest(), flush=True)
    elif args.sweep:
        sweep(args.sweep)
    elif args.output is not None:
        save(Job(args.law, args.size, args.blocks, args.fault), args.output)
    else:
        parser.error("select a runner mode")


if __name__ == "__main__":
    main()
