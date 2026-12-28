"""Fast loopback integration, independent state checks and transcript mutations."""

import io
import socket
import struct
import zlib
from dataclasses import replace
from hashlib import sha256

import pytest

from experiments import replica_runner as rr
from simtheory import replica_core as core
from simtheory import em_ledger, ledger


def require_law(law):
    if law == "radiate":
        pytest.importorskip("numpy")


@pytest.mark.parametrize("law", rr.LAWS)
@pytest.mark.parametrize("fault", rr.FAULTS)
def test_real_processes_and_replay(law, fault):
    require_law(law)
    job = rr.Job(law, 16, 3, fault)
    result, raw = rr.run(job)
    assert result.producer_pid != result.replica_pid
    assert result.rejected == {"none": "", "corrupt": "delta mismatch", "reorder": "height mismatch"}[fault]
    assert result.wall_ns >= result.produce_ns > 0
    assert result.verify_ns > 0
    assert rr.replay(raw) == (job, result.root)

    # Inspect the actual bytes independently of the runner's schedule/receipt builders.
    data = io.BytesIO(raw[rr.META.size : -32])
    assert rr.receive(data) == b"G" + rr.start(law, 16).blocks[0].encode()
    accepted = []
    requests = []
    replies = []
    for i in range(3 if fault == "none" else 4):
        req, ans = rr.receive(data), rr.receive(data)
        requests.append(req)
        replies.append(ans)
        if i == 1 and fault != "none":
            assert ans[:1] == b"R" and ans[1:41] == replies[0][1:41]
            assert ans[41:] == result.rejected.encode()
        else:
            block = rr.header(req)
            assert req[1:149] == block.encode()
            assert ans == b"A" + struct.pack("<Q", len(accepted) + 1) + block.state_root
            accepted.append(block)
    assert accepted[-1].state_root.hex() == result.root
    if fault == "reorder":
        assert requests[1] == requests[3]
    elif fault == "corrupt":
        assert requests[1][:153] == requests[2][:153]
        a, b = (zlib.decompress(req[153:]) for req in requests[1:3])
        assert a[:-1] == b[:-1] and a[-1] ^ b[-1] == 1
    assert rr.receive(data) == b"S" and rr.receive(data) == b"D" + replies[-1]
    assert not data.read()
    assert result.sent == sum(4 + len(req) for req in requests)
    assert result.received == sum(4 + len(ans) for ans in replies)


def test_deterministic_bytes_and_exclusive_save(tmp_path):
    path = tmp_path / "example.rr"
    job = rr.Job("em", 16, 3, "reorder")
    first = rr.save(job, path)
    second, data = rr.run(job)
    assert path.read_bytes() == data and first.root == second.root
    with pytest.raises(FileExistsError):
        rr.save(job, path)
    assert path.read_bytes() == data


@pytest.mark.parametrize("law", rr.LAWS)
def test_full_header_and_delta_before_commit(law, monkeypatch):
    require_law(law)
    peer = rr.Replica(law, 16)
    producer = rr.start(law, 16)
    old = peer.world, peer.tip, peer.image
    assert producer.world is not peer.world
    if law == "em":
        assert peer.image == em_ledger.genesis_bytes(peer.world)
    else:
        assert peer.tip.state_root.hex() == rr.ANCHORS[16]
    block = producer.advance()
    image = rr.snapshot(producer.world)
    diff = rr.delta(peer.image, image)

    def proposal(header, patch=diff):
        return b"B" + header.encode() + patch

    for changed, reason in (
        (replace(block, parent_hash=ledger.ZERO32), b"parent mismatch"),
        (replace(block, height=2), b"height mismatch"),
        (replace(block, state_root=ledger.ZERO32), b"ledger mismatch"),
        (replace(block, mass=1), b"ledger mismatch"),
        (replace(block, momentum=(0, 1)), b"ledger mismatch"),
        (replace(block, obstacle_impulse=(-1, 0)), b"ledger mismatch"),
        (replace(block, ruleset=1), b"ledger mismatch"),
        (replace(block, producer=bytes([1]) * 32), b"ledger mismatch"),
    ):
        assert peer.decide(proposal(changed)) == rr.receipt(old[1], reason)
    assert peer.decide(b"B") == rr.receipt(old[1], b"bad proposal")
    for patch in (b"", diff[:-1], diff + b"x", diff + zlib.compress(b""), b"\xff" * 4 + diff[4:]):
        assert peer.decide(proposal(block, patch)) == rr.receipt(old[1], b"malformed delta")
    assert peer.decide(proposal(block, rr.delta(peer.image, image[:-1] + bytes([image[-1] ^ 1])))) == rr.receipt(
        old[1], b"delta mismatch"
    )
    assert peer.world is old[0] and peer.tip is old[1] and rr.snapshot(peer.world) == peer.image == old[2]

    # A genuine header plus a correct state delta cannot bypass local execution.
    with monkeypatch.context() as patcher:

        def refuse(*args):
            raise ledger.InvalidBlock("forced local validation failure")

        patcher.setattr(ledger, "validate", refuse)
        assert peer.decide(proposal(block)) == rr.receipt(old[1], b"ledger mismatch")
    assert peer.decide(proposal(block)) == rr.receipt(block)
    assert peer.tip == block and peer.image == image and rr.snapshot(peer.world) == image
    assert peer.decide(proposal(block)) == rr.receipt(block, b"height mismatch")


@pytest.mark.parametrize("previous,target", [(b"x" * 90, b"ab"), (b"yz", bytes(10)), (b"", b""), (b"xx", b"xx")])
def test_delta_boundaries(previous, target):
    patch = rr.delta(previous, target)
    assert rr.restore(previous, patch, len(target)) == target
    with pytest.raises(ValueError):
        rr.restore(previous, patch[:4] + zlib.compress(bytes(1 << 18)), len(target))


def test_framing_and_partial_eof():
    sender, reader = socket.socketpair()
    with sender, reader:
        with reader.makefile("rb") as stream:
            wire = rr.frame(b"first") + rr.frame(b"second") + rr.frame(b"short")[:-1]
            for byte in wire:
                sender.sendall(bytes([byte]))
            sender.shutdown(socket.SHUT_WR)
            assert [rr.receive(stream), rr.receive(stream)] == [b"first", b"second"]
            with pytest.raises(ValueError, match="truncated"):
                rr.receive(stream)
    for size in (0, rr.MAX_FRAME + 1):
        with pytest.raises(ValueError, match="frame size"):
            rr.receive(io.BytesIO(struct.pack("!I", size)))


def test_tampered_transcript_even_with_a_fresh_checksum():
    _, data = rr.run(rr.Job("em", 16, 3, "reorder"))
    with pytest.raises(ValueError, match="checksum"):
        rr.replay(data[:-1])
    source = io.BytesIO(data[rr.META.size : -32])
    frames = [rr.receive(source) for _ in range(11)]  # genesis, four pairs, stop, done

    def reject(messages):
        body = data[: rr.META.size] + b"".join(map(rr.frame, messages))
        with pytest.raises(ValueError):
            rr.replay(body + sha256(body).digest())

    for index in (0, 1, 2, 3, 4, 9, 10):
        altered = frames.copy()
        altered[index] = altered[index][:-1] + bytes([altered[index][-1] ^ 1])
        reject(altered)
    reject(frames[:-2])
    reject(frames + [b"extra"])
    reject(frames[:3] + frames[5:])


def test_bad_job_and_registration(tmp_path, monkeypatch):
    for args in (("bad", 16), ("em", 17), ("em", 16, 33), ("em", 16, 1, "corrupt"), ("em", 16, True)):
        with pytest.raises(ValueError):
            rr.Job(*args)
    other = tmp_path / "unregistered"
    other.write_bytes(b"changed")
    monkeypatch.setattr(core, "PLAN", other)
    with pytest.raises(ValueError, match="registration"):
        rr.run(rr.Job("em", 16, 1))
