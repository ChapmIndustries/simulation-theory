"""Run the box ledger over TCP. Use python -m experiments.pos_tcp {coordinator,worker,local} -h.

One persistent IPv4 TCP connection per worker. One UTF-8 JSON object + LF per
message, no pipelining, duplicate keys or floats. Limits including LF: hello
and commit 1 KiB, everything else 2 MiB. Hashes and byte strings are lowercase
hex. Integer fields exclude bool. The coordinator supplies trusted parent rows.
Use loopback or a protected tunnel. There is no peer authentication here.

  W -> C  hello(version=1, worker)                     # zero-based slot
  C -> W  job(worker,tick,parent,width,height,start,end,seed,halo)
  W -> C  commit(worker,tick,parent,root)
  C -> W  challenge(worker,tick,parent,indices)        # only after ALL commits
  W -> C  open(worker,tick,parent,cells,openings)
  C -> W  stop()                                     # after last tick

The verb is the "type" key. Tick is the parent height, parent its block hash.
[start,end) covers full rows. Halo includes rows start-1 through end inclusive
with periodic wrapping. Cells is just the new strip, row-major. Root is a
pos.Tree over global coordinates. Each opening is [stripIndex,value,proof]
in challenge order. Proof is the list of sibling hashes from the leaf upward,
null for a promoted node. A new job or stop in place of challenge cancels a
commit round. No late replies or reconnects. Stdout is a separate JSONL log.

Coordinator: --join-timeout (30 s) for the entire roster, --timeout (5 s)
for a hello within that window and for EACH parallel phase (jobs through
commits, then challenges through openings). Deadlines use a monotonic clock,
never reset per chunk. A missing slot, EOF, socket error or deadline is a
timeout with a reason in the block record. Invalid replies are recorded
separately. Any fault discards the entire candidate and runs Chain.advance
from the untouched parent. Remaining workers share the next tick. Worker
--timeout (180 s) bounds connect and each send or receive, including waits
for peers and coordinator work. Set it above join and phase times plus slack.

Physics seed defaults to bytes(range(32)). Local uses a deterministic audit
seed for tests. Standalone coordinator draws a fresh beacon AFTER all commits
unless --audit-seed explicitly selects reproducible, predictable challenges.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, suppress
from dataclasses import asdict, dataclass, field
from pathlib import Path

from simtheory import ledger as L
from simtheory import pos as P
from simtheory.contracts import lattice_gas as lg

MAX_CELLS = 1 << 18
MAX_CHECKS = 256
MAX_WORKERS = 64
MAX_LINE = 2 << 20
SEED = bytes(range(32))
LOOPBACK = "127.0.0.1"


def emit(**fields) -> None:
    print(json.dumps(fields, separators=(",", ":")), flush=True)


class ProtocolError(ValueError):
    """A fixed reason code safe to include in the block report."""


def require(condition: bool, reason: str = "bad_format") -> None:
    if not condition:
        raise ProtocolError(reason)


def integer(x, lo: int, hi: int) -> bool:
    return type(x) is int and lo <= x <= hi


def unhex(s, size: int) -> bytes:
    require(type(s) is str and len(s) == size * 2)
    try:
        raw = bytes.fromhex(s)
    except ValueError as exc:
        raise ProtocolError("bad_hex") from exc
    require(raw.hex() == s)
    return raw


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def invalid_number(_):
    raise ValueError("non_integer")


def remaining(deadline: float) -> float:
    left = deadline - time.monotonic()
    if left <= 0:
        raise TimeoutError
    return left


@dataclass
class Link:
    sock: socket.socket
    sent: int = 0
    received: int = 0

    def send(self, msg: dict, deadline: float) -> None:
        data = memoryview((json.dumps(msg, separators=(",", ":")) + "\n").encode())
        require(len(data) <= MAX_LINE)
        while data:
            self.sock.settimeout(remaining(deadline))
            n = self.sock.send(data)
            if not n:
                raise EOFError
            self.sent += n
            data = data[n:]

    def read(self, deadline: float, limit: int = MAX_LINE) -> dict:
        data = bytearray()
        while len(data) < limit:
            self.sock.settimeout(remaining(deadline))
            chunk = self.sock.recv(min(65536, limit - len(data)))
            if not chunk:
                raise EOFError
            self.received += len(chunk)
            data.extend(chunk)
            if b"\n" in chunk:
                remaining(deadline)
                require(chunk.index(b"\n") == len(chunk) - 1)
                msg = json.loads(data.decode("utf-8"), object_pairs_hook=unique,
                                 parse_float=invalid_number, parse_constant=invalid_number)
                require(type(msg) is dict)
                return msg
        raise ValueError("line_too_long")


def envelope(msg: dict, kind: str, tag: dict, *extra: str) -> None:
    require(msg.keys() == {"type", *tag, *extra} and msg["type"] == kind)
    for key, value in tag.items():
        require(type(msg[key]) is type(value) and msg[key] == value)


def geometry(width, height) -> bool:
    return (integer(width, 4, L.MAX_SIDE) and integer(height, 4, L.MAX_SIDE)
            and width * height <= MAX_CELLS)


def strip_tree(cells: bytes, width: int, start: int) -> P.Tree:
    return P.Tree({(i % width, start + i // width): v for i, v in enumerate(cells)})


def compute(job: dict) -> P.Tree:
    """fast.step wraps q within the full row. Only the two disposable rows see a false r seam."""
    import numpy as np

    from simtheory import fast

    w, h, a, b = (job[key] for key in ("width", "height", "start", "end"))
    require(geometry(w, h) and integer(a, 0, h - 1) and integer(b, a + 1, h))
    seed = unhex(job["seed"], 32)
    halo = unhex(job["halo"], w * (b - a + 2))
    require(max(halo) <= lg.CHANNEL_MASK)
    cells = np.frombuffer(halo, dtype=np.uint8).reshape(-1, w)
    # fast.tie_bits_lazy assumes its array starts at world row 0. This strip need not.
    bits = np.zeros_like(cells)
    rows, cols = np.nonzero(np.isin(cells, fast.TIE_STATES))
    for r, q in zip(rows.tolist(), cols.tolist(), strict=True):
        bits[r, q] = lg.tie_bit(seed, job["tick"], q, (a - 1 + r) % h)
    nxt, _ = fast.step(cells, bits)
    return strip_tree(nxt[1:-1].tobytes(), w, a)


def openings(tree: P.Tree, indices: list[int]) -> list[list]:
    return [[i, tree.values[i], [s.hex() if s is not None else None for s in tree.proof(i)]]
            for i in indices]


def worker(args: argparse.Namespace) -> None:
    # Import before registration so a cold NumPy start is covered by the join deadline.
    from simtheory import fast  # noqa: F401

    def deadline():
        return time.monotonic() + args.timeout

    wid = args.worker_id
    with socket.create_connection((args.host, args.port), timeout=args.timeout) as sock:
        link = Link(sock)
        link.send(dict(type="hello", version=1, worker=wid), deadline())
        tick = 0
        job = link.read(deadline())
        while True:
            if job == {"type": "stop"}:
                return
            envelope(job, "job", dict(worker=wid, tick=tick), "parent", "width", "height",
                     "start", "end", "seed", "halo")
            unhex(job["parent"], 32)
            tag = dict(worker=wid, tick=tick, parent=job["parent"])
            tree = compute(job)
            link.send(dict(type="commit", **tag, root=tree.root.hex()), deadline())
            msg = link.read(deadline())
            # If a different worker missed its commit the next job supersedes this one.
            if msg.get("type") != "challenge":
                job = msg
                tick += 1
                continue
            envelope(msg, "challenge", tag, "indices")
            idx = msg["indices"]
            require(type(idx) is list and 1 <= len(idx) <= MAX_CHECKS)
            require(all(integer(i, 0, len(tree.keys) - 1) for i in idx) and len(set(idx)) == len(idx))
            if tick == 0 and args.fault == "stall":
                emit(event="stalled")
                with suppress(EOFError, OSError):
                    link.read(deadline())
                return
            ops = openings(tree, idx)
            if tick == 0 and args.fault == "bad-opening":
                ops[0][1] ^= 1
            link.send(dict(type="open", **tag, cells=bytes(tree.values).hex(), openings=ops), deadline())
            if tick == 0 and args.fault == "bad-opening":
                return
            tick += 1
            job = link.read(deadline())


@dataclass
class Region:
    worker: int
    start: int
    end: int
    status: str = "pending"
    reason: str = ""
    root: str | None = None
    indices: list[int] = field(default_factory=list)

    def job(self, parent: L.World, seed: bytes, tag: dict) -> dict:
        w = parent.width
        offsets = (parent.idx(0, r) for r in range(self.start - 1, self.end + 1))
        halo = b"".join(parent.cells[i:i + w] for i in offsets)
        return dict(type="job", **tag, seed=seed.hex(), width=w, height=parent.height,
                    start=self.start, end=self.end, halo=halo.hex())

    def verify(self, msg: dict, tag: dict, parent: L.World, seed: bytes) -> bytes:
        """Verify a complete reply against our own assignment and challenge. Return only bound bytes."""
        envelope(msg, "open", tag, "cells", "openings")
        width = parent.width
        n = (self.end - self.start) * width
        root = unhex(self.root, 32)
        ops = msg["openings"]
        require(type(ops) is list and len(ops) == len(self.indices), "opening_count")
        cells = unhex(msg["cells"], n)
        require(max(cells) <= lg.CHANNEL_MASK, "illegal_cell")
        for i, op in zip(self.indices, ops, strict=True):
            require(type(op) is list and len(op) == 3, "opening_shape")
            j, val, path = op
            require(type(j) is int and j == i and integer(val, 0, lg.CHANNEL_MASK), "index_or_value")
            require(type(path) is list and len(path) == (n - 1).bit_length(), "proof_length")
            proof = [None if s is None else unhex(s, 32) for s in path]
            coord = (i % width, self.start + i // width)
            leaf = P.leaf_hash(*coord, val)
            require(P.verify_proof(root, n, i, leaf, proof), "proof_mismatch")
            require(val == cells[i], "opened_value_mismatch")
            require(val == P.recompute_cell(parent, seed, tag["tick"], coord), "wrong_cell")
        # Even an unchecked byte could have been swapped after the challenge.
        require(strip_tree(cells, width, self.start).root == root, "payload_root_mismatch")
        return cells


def exchange(link: Link, request: dict, deadline: float, region: Region) -> dict | None:
    """One request/reply, one deadline across both directions. Only this thread touches this slot."""
    committing = request["type"] == "job"
    try:
        link.send(request, deadline)
        return link.read(deadline, 1024 if committing else MAX_LINE)
    except (EOFError, OSError) as exc:
        region.status = "timeout"
        region.reason = "deadline" if isinstance(exc, TimeoutError) else type(exc).__name__
    except (ValueError, RecursionError):
        region.status = "bad_commit" if committing else "bad_opening"
        region.reason = "malformed_frame"
    return None


def phase(pool: ThreadPoolExecutor, links: dict[int, Link], regions: list[Region],
          requests: dict[int, dict], timeout: float) -> dict[int, dict | None]:
    """No caller sees any reply until every slot has replied or failed."""
    deadline = time.monotonic() + timeout
    futures = {r.worker: pool.submit(exchange, links[r.worker], requests[r.worker], deadline, r)
               for r in regions if r.worker in links}
    return {wid: future.result() for wid, future in futures.items()}


def check_replies(chain: L.Chain, regions: list[Region], tags: dict[int, dict],
                  replies: dict[int, dict | None]) -> L.World | None:
    """Audit every responding worker, including those after the first failure."""
    cells = bytearray()
    for r in regions:
        msg = replies[r.worker]
        if msg is None:
            continue
        try:
            cells.extend(r.verify(msg, tags[r.worker], chain.world, chain.seed))
            r.status = "ok"
        except ProtocolError as exc:
            r.reason = str(exc)
            r.status = "wrong_cell" if r.reason == "wrong_cell" else "bad_opening"
    if any(r.status != "ok" for r in regions):
        return None
    return L.World(chain.world.width, chain.world.height, cells)


def append_candidate(chain: L.Chain, world: L.World | None) -> str:
    """Return a fallback reason or append the same canonical header as the scalar ledger."""
    if world is None:
        return "open"
    prev = chain.blocks[-1]
    block = L.block_for(world, prev, (0, 0))  # This experiment has no obstacles.
    if block.mass != prev.mass or block.momentum != prev.momentum:
        return "conservation"
    chain.world = world
    chain.blocks.append(block)
    return ""


def run_block(chain: L.Chain, roster: list[int], links: dict[int, Link],
              pool: ThreadPoolExecutor, args: argparse.Namespace) -> dict:
    """One transaction: never modify chain.world while a result is still under review."""
    start_ns = time.perf_counter_ns()
    parent, prev = chain.world, chain.blocks[-1]
    w, h, tick, ph = parent.width, parent.height, prev.height, prev.hash().hex()
    n = len(roster)
    regions = [Region(wid, h * i // n, h * (i + 1) // n) for i, wid in enumerate(roster)]
    tags = {wid: dict(worker=wid, tick=tick, parent=ph) for wid in roster}
    for link in links.values():
        link.sent = link.received = 0

    jobs = {r.worker: r.job(parent, chain.seed, tags[r.worker]) for r in regions if r.worker in links}
    commits = phase(pool, links, regions, jobs, args.timeout)
    for r in regions:
        if r.worker not in links:
            r.status, r.reason = "timeout", "join"
        msg = commits.get(r.worker)
        if msg is None:
            continue
        try:
            envelope(msg, "commit", tags[r.worker], "root")
            r.root = unhex(msg["root"], 32).hex()
            r.status = "committed"
        except ProtocolError:
            r.status, r.reason = "bad_commit", "identity_or_root"

    beacon = challenge = None
    check_ns = 0
    fallback = "commit" if n else "no_workers"
    if regions and all(r.status == "committed" for r in regions):
        # No challenge is selected or sent until every slot has one immutable commitment.
        beacon = (os.urandom(32) if args.audit_seed is None
                  else L.H(b"tcp-beacon", args.audit_seed + L.u64(tick)))
        roots = [unhex(r.root, 32) for r in regions]
        challenge = P.challenge(prev.hash(), roots, beacon)
        requests: dict[int, dict] = {}
        for r in regions:
            r.indices = P.pick_cells(challenge, r.worker, (r.end - r.start) * w, args.checks)
            requests[r.worker] = dict(type="challenge", **tags[r.worker], indices=r.indices)
        replies = phase(pool, links, regions, requests, args.timeout)
        checking = time.perf_counter_ns()
        candidate = check_replies(chain, regions, tags, replies)
        check_ns = time.perf_counter_ns() - checking
        fallback = append_candidate(chain, candidate)

    if fallback:
        chain.advance()
    block = chain.blocks[-1]
    tx = sum(link.sent for link in links.values())
    rx = sum(link.received for link in links.values())
    for r in regions:
        if r.status not in ("committed", "ok") and r.worker in links:
            links.pop(r.worker).sock.close()
    return dict(event="block", height=block.height, parent_hash=ph, block_hash=block.hash().hex(),
                state_root=block.state_root.hex(), header=block.encode().hex(),
                beacon=beacon and beacon.hex(), challenge=challenge and challenge.hex(),
                regions=[asdict(r) for r in regions], recomputed=bool(fallback), fallback=fallback,
                sent_bytes=tx, received_bytes=rx, wire_bytes=tx + rx, check_ns=check_ns,
                wall_ns=time.perf_counter_ns() - start_ns)


def join(listener: socket.socket, stack: ExitStack, args: argparse.Namespace) -> dict[int, Link]:
    links: dict[int, Link] = {}
    deadline = time.monotonic() + args.join_timeout
    while len(links) < args.workers:
        try:
            listener.settimeout(remaining(deadline))
            sock, _ = listener.accept()
        except TimeoutError:
            break
        link = Link(sock)
        try:
            msg = link.read(min(deadline, time.monotonic() + args.timeout), 1024)
            envelope(msg, "hello", dict(version=1), "worker")
            wid = msg["worker"]
            require(integer(wid, 0, args.workers - 1) and wid not in links)
        except (EOFError, OSError, ValueError, RecursionError):
            sock.close()
            continue
        stack.callback(sock.close)
        links[wid] = link
    return links


def coordinator(args: argparse.Namespace) -> None:
    chain = L.Chain.start(args.seed, args.width, args.height, 1, 4)
    with ExitStack() as stack, ThreadPoolExecutor(max_workers=args.workers) as pool:
        with socket.create_server((args.host, args.port), backlog=args.workers) as listener:
            emit(event="listening", port=listener.getsockname()[1], workers=args.workers,
                 width=args.width, height=args.height, seed=args.seed.hex(), checks=args.checks,
                 audit="fresh" if args.audit_seed is None else "deterministic",
                 genesis_hash=chain.blocks[0].hash().hex())
            links = join(listener, stack, args)
        roster = list(range(args.workers))
        recomputed = 0
        for _ in range(args.blocks):
            record = run_block(chain, roster, links, pool, args)
            emit(**record)
            recomputed += int(record["recomputed"])
            roster = sorted(links)
        deadline = time.monotonic() + args.timeout
        for link in links.values():
            with suppress(OSError, EOFError):
                link.send(dict(type="stop"), deadline)
        tip = chain.blocks[-1]
        emit(event="summary", blocks=tip.height, state_root=tip.state_root.hex(),
             block_hash=tip.hash().hex(), recomputed=recomputed)


def reap(child: subprocess.Popen) -> None:
    if child.poll() is None:
        child.kill()
    child.wait()


def local(args: argparse.Namespace) -> None:
    """Launch standalone CLI processes. The parent only relays stdout and the port."""
    here = Path(__file__).resolve()
    env = os.environ.copy()
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["PYTHONPATH"] = os.pathsep.join((str(here.parents[1] / "src"), env.get("PYTHONPATH", "")))
    cmd = [sys.executable, str(here)]
    with ExitStack() as stack:
        server = subprocess.Popen(
            [*cmd, "coordinator", "--host", LOOPBACK, "--port", "0",
             "--workers", str(args.workers), "--blocks", str(args.blocks),
             "--width", str(args.width), "--height", str(args.height),
             "--checks", str(args.checks), "--seed", args.seed.hex(), "--audit-seed", args.audit_seed.hex(),
             "--timeout", str(args.timeout), "--join-timeout", str(args.join_timeout)],
            stdout=subprocess.PIPE, text=True, env=env)
        stack.callback(reap, server)
        assert server.stdout is not None
        stream = stack.enter_context(server.stdout)
        ready = stream.readline()
        port = json.loads(ready)["port"]
        print(ready, end="", flush=True)
        children = []
        for wid in range(args.workers):
            proc = subprocess.Popen(
                [*cmd, "worker", "--host", LOOPBACK, "--port", str(port), "--worker-id", str(wid),
                 "--timeout", str(args.join_timeout + 2 * args.timeout + 60)], env=env)
            stack.callback(reap, proc)
            children.append(proc)
        for line in stream:
            print(line, end="", flush=True)
        if server.wait(timeout=5) or any(p.wait(timeout=5) for p in children):
            raise RuntimeError("local child failed")


def parse_seed(value: str) -> bytes:
    try:
        return unhex(value, 32)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected 64 lowercase hex digits") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Networked FHP-I replica experiment")
    roles = parser.add_subparsers(dest="role", required=True)
    for name in ("coordinator", "worker", "local"):
        p = roles.add_parser(name)
        p.add_argument("--timeout", type=float, default=180 if name == "worker" else 5, help="seconds")
        if name != "local":
            p.add_argument("--host", default=LOOPBACK, help="coordinator IPv4 address")
            p.add_argument("--port", type=int, default=8765)
        if name == "worker":
            p.add_argument("--worker-id", type=int, required=True, help="zero-based slot")
            p.add_argument("--fault", choices=("bad-opening", "stall"), help="test only, first tick")
        else:
            p.add_argument("--workers", type=int, default=3)
            p.add_argument("--blocks", type=int, default=20)
            p.add_argument("--width", type=int, default=64)
            p.add_argument("--height", type=int, default=64)
            p.add_argument("--checks", type=int, default=16, help="distinct samples per worker (1..256)")
            p.add_argument("--seed", type=parse_seed, default=SEED, help="32-byte physics seed in hex")
            p.add_argument("--audit-seed", type=parse_seed, default=bytes(32) if name == "local" else None,
                           help="repeatable audit draws for testing (32 bytes in hex)")
            p.add_argument("--join-timeout", type=float, default=30, help="roster deadline in seconds")
    args = parser.parse_args()
    max_timeout = 3 * 86400 + 60 if args.role == "worker" else 86400
    if not 0 < args.timeout <= max_timeout:
        parser.error(f"timeout must be in (0,{max_timeout}] seconds")
    min_port = 1 if args.role == "worker" else 0
    if args.role != "local" and not min_port <= args.port <= 65535:
        parser.error("invalid port (zero allowed for coordinator only)")
    if args.role == "worker":
        if not 0 <= args.worker_id < MAX_WORKERS:
            parser.error("worker-id must be in 0..63")
        worker(args)
        return
    if not geometry(args.width, args.height):
        parser.error("sides must be 4..65536, at most 262144 cells")
    if not 1 <= args.workers <= min(MAX_WORKERS, args.height):
        parser.error("use 1..64 workers and at least one row per worker")
    if not (1 <= args.checks <= MAX_CHECKS and 1 <= args.blocks <= L.U64_MAX and 0 < args.join_timeout <= 86400):
        parser.error("use 1..256 checks, positive u64 block count and join-timeout in (0,86400]")
    if args.role == "local":
        local(args)
    else:
        coordinator(args)


if __name__ == "__main__":
    main()
