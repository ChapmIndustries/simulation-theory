"""End-to-end TCP checks on loopback. Use the scalar ledger as the independent oracle."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from pathlib import Path

import pytest

pytest.importorskip("numpy")

from experiments import pos_tcp as tcp
from simtheory import ledger as L
from simtheory import pos as P

ROOT = Path(__file__).resolve().parents[1]
CLI = (sys.executable, "-m", "experiments.pos_tcp")
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join((str(ROOT / "src"), str(ROOT))), OPENBLAS_NUM_THREADS="1")
SEED = bytes(range(32))


def test_local_twenty_blocks_match_scalar_chain():
    run = subprocess.run(
        [*CLI, "local", "--workers", "3", "--blocks", "20", "--width", "64", "--height", "64",
         "--checks", "16", "--timeout", "5", "--join-timeout", "15"],
        cwd=ROOT, env=ENV, check=True, timeout=25, stdout=subprocess.PIPE, text=True,
    )
    events = [json.loads(line) for line in run.stdout.splitlines()]
    blocks = [event for event in events if event["event"] == "block"]
    assert len(blocks) == 20
    chain = L.Chain.start(SEED, 64, 64, 1, 4)
    for record in blocks:
        block = chain.advance()
        assert record["height"] == block.height
        assert record["parent_hash"] == block.parent_hash.hex()
        assert record["state_root"] == block.state_root.hex()
        assert record["block_hash"] == block.hash().hex()
        # Whole-block fallback would also give the correct root.
        assert record["recomputed"] is False
        assert record["wire_bytes"] > 0
        assert 0 < record["check_ns"] <= record["wall_ns"]
        assert sorted(r["worker"] for r in record["regions"]) == [0, 1, 2]
        assert record["header"] == block.encode().hex()
        beacon = L.H(b"tcp-beacon", bytes(32) + L.u64(block.height - 1))
        roots = [bytes.fromhex(r["root"]) for r in record["regions"]]
        challenge = P.challenge(block.parent_hash, roots, beacon)
        assert record["beacon"] == beacon.hex() and record["challenge"] == challenge.hex()
        for region in record["regions"]:
            i = region["worker"]
            rows = range(64 * i // 3, 64 * (i + 1) // 3)
            tree = P.Tree({(q, r): chain.world.get(q, r) for r in rows for q in range(64)})
            assert region["root"] == tree.root.hex()
            assert region["status"] == "ok"
            assert len(region["indices"]) == len(set(region["indices"])) == 16
            assert region["indices"] == P.pick_cells(challenge, i, len(tree.keys), 16)
    assert events[-1]["event"] == "summary"
    assert events[-1]["blocks"] == 20
    assert events[-1]["state_root"] == chain.blocks[-1].state_root.hex()


async def _fault_case(case):
    children = []

    async def start(role, *args):
        child = await asyncio.create_subprocess_exec(
            *CLI, role, "--host", "127.0.0.1", *args, cwd=ROOT, env=ENV, stdout=asyncio.subprocess.PIPE,
        )
        children.append(child)
        return child

    try:
        # Bound every read, including the readiness signals. Let the kernel choose the port.
        async with asyncio.timeout(10):
            server = await start("coordinator", "--port", "0", "--workers", "1", "--blocks", "1",
                                 "--width", "13", "--height", "11", "--checks", "5",
                                 "--timeout", "1" if case == "stall" else "4")
            ready = json.loads(await server.stdout.readline())
            assert ready["event"] == "listening"
            worker = await start("worker", "--port", str(ready["port"]), "--worker-id", "0",
                                 "--fault", "stall" if case == "kill" else case)
            if case in ("stall", "kill"):
                # Kill only once the worker committed and received its challenge. No sleeps.
                assert json.loads(await worker.stdout.readline())["event"] == "stalled"
                if case == "kill":
                    worker.kill()
                    assert await worker.wait() != 0
            data, _ = await server.communicate()
            assert server.returncode == 0
            if case == "bad-opening":
                assert await worker.wait() == 0
            events = [json.loads(line) for line in data.splitlines()]
            (record,) = [event for event in events if event["event"] == "block"]
            return record
    finally:
        for child in children:
            if child.returncode is None:
                try:
                    child.kill()
                except ProcessLookupError:
                    pass
            await asyncio.wait_for(child.wait(), timeout=2)


@pytest.mark.parametrize("case", ["bad-opening", "kill", "stall"])
def test_worker_failure_recomputes_block(case):
    record = asyncio.run(_fault_case(case))
    (region,) = record["regions"]
    assert region["worker"] == 0
    assert len(bytes.fromhex(region["root"])) == 32
    assert len(region["indices"]) == 5
    assert region["status"] == ("bad_opening" if case == "bad-opening" else "timeout")
    if case == "stall":
        assert region["reason"] == "deadline"
    elif case == "bad-opening":
        assert region["reason"] == "proof_mismatch"
    else:
        assert region["reason"] != "deadline"
    assert record["recomputed"] is True
    expected = L.Chain.start(SEED, 13, 11, 1, 4).advance()
    assert record["state_root"] == expected.state_root.hex()
    assert record["block_hash"] == expected.hash().hex()


@contextmanager
def _peers(count):
    """Real loopback TCP streams for scripted peers. Keep all reads and joins bounded."""
    with ExitStack() as stack:
        listener = stack.enter_context(socket.create_server(("127.0.0.1", 0)))
        listener.settimeout(3)
        links, clients = {}, {}
        for wid in range(count):
            client = stack.enter_context(socket.create_connection(listener.getsockname(), timeout=3))
            server = stack.enter_context(listener.accept()[0])
            links[wid], clients[wid] = tcp.Link(server), tcp.Link(client)
        yield links, clients


CONFIG = argparse.Namespace(timeout=3, audit_seed=bytes(32), checks=3)


def _commit(peer, deadline, fault=None):
    job = peer.read(deadline)
    assert job["type"] == "job" and "indices" not in job
    tag = {k: job[k] for k in ("worker", "tick", "parent")}
    tree = tcp.compute(job)
    if fault == "false_state":
        # Valid proofs and full payload, but every committed byte is wrong.
        tree = P.Tree({c: v ^ 1 for c, v in zip(tree.keys, tree.values, strict=True)})
    if fault == "wrong_tick":
        tag["tick"] += 1
    peer.send(dict(type="commit", **tag, root=tree.root.hex()), deadline)
    return tree, tag


def _reply(peer, fault=None):
    deadline = time.monotonic() + 4
    tree, tag = _commit(peer, deadline, fault)
    challenge = peer.read(deadline)
    assert challenge["type"] == "challenge"
    indices = challenge["indices"]
    ops = tcp.openings(tree, indices)
    body = bytearray(tree.values)
    if fault == "swap":
        body[next(i for i in range(len(body)) if i not in indices)] ^= 1
    elif fault == "extra_level":
        ops[0][2].append(None)
    elif fault == "duplicate":
        ops[1] = ops[0]
    elif fault == "boolean":
        tag["tick"] = False
    elif fault == "missing":
        ops.pop()
    peer.send(dict(type="open", **tag, cells=body.hex(), openings=ops), deadline)


@pytest.mark.parametrize(("fault", "reason"), [
    ("false_state", "wrong_cell"), ("swap", "payload_root_mismatch"),
    ("extra_level", "proof_length"), ("duplicate", "index_or_value"),
    ("boolean", "bad_format"), ("missing", "opening_count"),
])
def test_bad_reply_discards_whole_block(fault, reason):
    chain = L.Chain.start(SEED, 9, 7, 1, 4)
    with _peers(2) as (links, peers), ThreadPoolExecutor(4) as pool:
        good = pool.submit(_reply, peers[0])
        bad = pool.submit(_reply, peers[1], fault)
        block = tcp.run_block(chain, [0, 1], links, pool, CONFIG)
        good.result(timeout=4)
        bad.result(timeout=4)
        assert sorted(links) == [0]
        assert block["sent_bytes"] == sum(p.received for p in peers.values())
        assert block["received_bytes"] == sum(p.sent for p in peers.values())
        assert block["wire_bytes"] == block["sent_bytes"] + block["received_bytes"]
    assert block["recomputed"] and block["regions"][0]["status"] == "ok"
    assert block["regions"][1]["reason"] == reason
    assert len(chain.blocks) == 2 and L.replay(chain, 9, 7, 1, 4)


def test_commit_barrier_then_reassign_on_new_parent(monkeypatch):
    chain = L.Chain.start(SEED, 7, 5, 1, 4)
    with _peers(2) as (links, peers), ThreadPoolExecutor(4) as pool:
        deadline = time.monotonic() + 4
        first = pool.submit(tcp.run_block, chain, [0, 1], links, pool, CONFIG)
        _commit(peers[1], deadline)
        _commit(peers[0], deadline, "wrong_tick")
        aborted = first.result(timeout=4)
        assert aborted["recomputed"] and aborted["challenge"] is None
        assert [r["status"] for r in aborted["regions"]] == ["bad_commit", "committed"]
        assert all(r["indices"] == [] for r in aborted["regions"])
        assert sorted(links) == [1]
        # If a challenge leaked to slot 1, the next read would see it instead of a new job.
        with monkeypatch.context() as patch:
            patch.setattr(L, "step", lambda *_: pytest.fail("honest path did a full ledger step"))
            survivor = pool.submit(_reply, peers[1])
            second = tcp.run_block(chain, [1], links, pool, CONFIG)
            survivor.result(timeout=4)
        assert not second["recomputed"] and second["parent_hash"] == aborted["block_hash"]
        assert [(r["start"], r["end"]) for r in second["regions"]] == [(0, 5)]
    assert len(chain.blocks) == 3 and L.replay(chain, 7, 5, 1, 4)


@pytest.mark.parametrize("line", [b'{"a":1,"a":2}\n', b'{"a":0.0}\n', b'{bad}\n', b"x" * 32])
def test_invalid_or_overlong_frame(line):
    with _peers(1) as (links, peers):
        peers[0].sock.sendall(line)
        with pytest.raises(ValueError):
            links[0].read(time.monotonic() + 1, limit=32)


def test_one_row_strips_open_every_leaf_including_promotions():
    chain = L.Chain.start(bytes(reversed(SEED)), 5, 4, 1, 4)
    args = argparse.Namespace(timeout=3, audit_seed=None, checks=256)
    with _peers(4) as (links, peers), ThreadPoolExecutor(8) as pool:
        workers = [pool.submit(_reply, peer) for peer in peers.values()]
        block = tcp.run_block(chain, sorted(links), links, pool, args)
        for worker in workers:
            worker.result(timeout=4)
    assert not block["recomputed"]
    assert all(sorted(r["indices"]) == list(range(5)) for r in block["regions"])
    assert L.replay(chain, 5, 4, 1, 4)


def test_missing_worker_then_no_workers_still_append_exactly_once():
    chain = L.Chain.start(SEED, 5, 4, 1, 4)
    with ThreadPoolExecutor(1) as pool:
        first = tcp.run_block(chain, [0], {}, pool, CONFIG)
        second = tcp.run_block(chain, [], {}, pool, CONFIG)
    assert first["regions"][0]["status"] == "timeout"
    assert first["regions"][0]["reason"] == "join"
    assert second["fallback"] == "no_workers"
    assert first["recomputed"] and second["recomputed"]
    assert len(chain.blocks) == 3 and L.replay(chain, 5, 4, 1, 4)
