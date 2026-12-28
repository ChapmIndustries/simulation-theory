"""Shared replica-runner machinery: two-process protocol framing, chain start,
snapshots and deltas, the full-replay Replica, and registration pin checks.

Moved verbatim from experiments/replica_runner.py so other experiments import it
from src (AGENTS.md shared-helper rule; Codex P1 on PR 126).
"""

from __future__ import annotations

import struct
import zlib
from collections.abc import Iterator
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any, BinaryIO

from simtheory import em_ledger, ledger
from simtheory.contracts.lattice_em import EMState
from simtheory.contracts.rational_phase_walk import encode

ROOT = Path(__file__).resolve().parents[2]
SPOT_PLAN = ROOT / "runs/2026-12-27_em_spot_REGISTRATION.md"
SPOT_PIN = "2eba9746de125803501289afc6a792609561805d8459ed6bac95abce3fc474ce"
PLAN = ROOT / "runs/2026-12-27_replica_runner_REGISTRATION.md"
PIN = "89ef7818d7fb6d69d65ced970cf532ef44db3b0d4cf7bd97a18aa5a506185792"
LAWS = ("radiate", "em")
FAULTS = ("none", "corrupt", "reorder")
ANCHORS = {
    16: "eefd8be4df8103f716deb63c3def4cbb44afbb5ce1f7d64b6bffb1d2dbed397e",
    32: "05d1e744ef536665465ea2fe2ac9ef4f0c90952413dc0fa2a313dfeb7a804d21",
    64: "3009e4e22758dfad369b9d782aa7b78c1349e13d2052b2f8ed098bba082186b8",
}
TIP = "957239a2f1eb55ac8f7bbe322e21ec56fd899478b1753d873f783a3495d588f4"
HOST = "127.0.0.1"
TIMEOUT = 60
MAX_FRAME = 8 << 20
LENGTH = struct.Struct("!I")
HEADER = struct.Struct("<32sQI32sQ4q32s")
META = struct.Struct("!4sBBBB")
TIMING = struct.Struct("!Q")


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


@dataclass(frozen=True)
class Job:
    law: str
    size: int
    blocks: int = 32
    fault: str = "none"

    def __post_init__(self) -> None:
        require(self.law in LAWS and self.fault in FAULTS, "unknown law or fault")
        require(type(self.size) is int and self.size in ANCHORS, "unsupported side")
        require(type(self.blocks) is int and 1 <= self.blocks <= 32, "bad block count")
        require(self.fault == "none" or self.blocks >= 3, "fault needs three blocks")

    def schedule(self) -> Iterator[tuple[int, bytes]]:
        for height in range(1, self.blocks + 1):
            if height == 2 and self.fault != "none":
                yield (2, b"delta mismatch") if self.fault == "corrupt" else (3, b"height mismatch")
            yield height, b""

    def prefix(self) -> bytes:
        return META.pack(b"RR01", LAWS.index(self.law), self.size, self.blocks, FAULTS.index(self.fault))

    def check_tip(self, tip: ledger.Block) -> None:
        require(tip.height == self.blocks, "incomplete chain")
        if (self.law, self.size, self.blocks) == ("radiate", 16, 32):
            require(tip.state_root.hex() == TIP, "historical control mismatch")


def start(law: str, n: int) -> Any:
    """Local fixed recipes. No peer-provided genesis, array or state object."""
    if law == "em":
        state = EMState.vacuum(n, n)
        for y in range(n):
            state.pos[y] = [8] * n
            state.neg[y] = [8] * n
            state.ex[y] = [4] * n
        state.bz[n // 2][n // 2] = 128
        return em_ledger.Chain.start(state)

    from simtheory import radiate_ledger as rad
    from simtheory.contracts.walk_radiate import RULE

    # Public genesis token order is port, y, x, real/imaginary.
    values = [0] * (8 * n * n)
    for port, value in enumerate((-5, 5, 5, 5)):
        values[2 * ((port + 1) * n * n - 1)] = value
    values[2 * (2 * n * n + (n - 1) * n + 1) + 1] = 2
    values[2 * (n - 2)] = -1
    token = struct.pack("<IIIBB", RULE, 16, n, 1, 1) + b"".join(map(encode, values))
    return rad.Chain.start(rad.read_genesis(token, bytes.fromhex(ANCHORS[n])))


def snapshot(state: Any) -> bytes:
    if isinstance(state, EMState):
        # Generalize the EM genesis preimage to any tick.
        head = struct.pack("<4Q", state.ruleset, state.width, state.height, state.tick)
        row = struct.Struct(f"<{state.width}q")
        return head + b"".join(row.pack(*line) for grid in state.grids() for line in grid)
    from simtheory import radiate_ledger as rad

    return rad.snapshot_bytes(state)


def xor_bytes(previous: bytes, target: bytes) -> bytes:
    """Truncate or zero-extend the old image to the target length, then XOR."""
    old = int.from_bytes(previous[: len(target)], "little")
    return (old ^ int.from_bytes(target, "little")).to_bytes(len(target), "little")


def delta(previous: bytes, target: bytes, corrupt: bool = False) -> bytes:
    diff = xor_bytes(previous, target)
    if corrupt:
        diff = diff[:-1] + bytes([diff[-1] ^ 1])
    return LENGTH.pack(len(target)) + zlib.compress(diff, level=1)


def restore(previous: bytes, patch: bytes, size: int) -> bytes:
    """Use a locally derived limit. Disallow extra streams, tails and short output."""
    if len(patch) < LENGTH.size or LENGTH.unpack_from(patch)[0] != size:
        raise ValueError("delta length")
    decoder = zlib.decompressobj()
    diff = decoder.decompress(patch[LENGTH.size :], size + 1)
    require(len(diff) == size and decoder.eof and not decoder.unused_data, "bad compression")
    return xor_bytes(previous, diff)


def frame(data: bytes) -> bytes:
    require(0 < len(data) <= MAX_FRAME, "bad frame size")
    return LENGTH.pack(len(data)) + data


def read_exact(stream: BinaryIO, size: int) -> bytes:
    # Both socket.makefile('rb') and BytesIO buffer until size or EOF.
    data = stream.read(size)
    require(len(data) == size, "truncated stream")
    return data


def receive(stream: BinaryIO) -> bytes:
    (size,) = LENGTH.unpack(read_exact(stream, LENGTH.size))
    require(0 < size <= MAX_FRAME, "bad frame size")
    return read_exact(stream, size)


def header(proposal: bytes) -> ledger.Block:
    require(proposal[:1] == b"B" and len(proposal) >= 1 + HEADER.size, "bad proposal")
    parent, height, rule, root, mass, x, y, i, j, producer = HEADER.unpack_from(proposal, 1)
    return ledger.Block(parent, height, rule, root, mass, (x, y), (i, j), producer)


def receipt(tip: ledger.Block, reason: bytes = b"") -> bytes:
    return (b"R" if reason else b"A") + ledger.u64(tip.height) + tip.state_root + reason


class Replica:
    """Only a complete local transition may replace the last accepted state."""

    def __init__(self, law: str, n: int):
        chain = start(law, n)
        self.world = chain.world
        self.tip: ledger.Block = chain.blocks[0]
        self.image = snapshot(self.world)

    def decide(self, proposal: bytes) -> bytes:
        try:
            block = header(proposal)
        except ValueError:
            return receipt(self.tip, b"bad proposal")
        if block.height != self.tip.height + 1:
            return receipt(self.tip, b"height mismatch")
        if block.parent_hash != self.tip.hash():
            return receipt(self.tip, b"parent mismatch")
        try:
            after = ledger.validate(self.world, self.tip, block)
        except ledger.InvalidBlock:
            return receipt(self.tip, b"ledger mismatch")
        image = snapshot(after)
        try:
            claimed = restore(self.image, proposal[1 + HEADER.size :], len(image))
        except (ValueError, zlib.error):
            return receipt(self.tip, b"malformed delta")
        if image != claimed:
            return receipt(self.tip, b"delta mismatch")
        self.world, self.tip, self.image = after, block, image
        return receipt(self.tip)


def check_plan() -> None:
    require(sha256(PLAN.read_bytes()).hexdigest() == PIN, "registration changed")


def check_spot_plan() -> None:
    require(sha256(SPOT_PLAN.read_bytes()).hexdigest() == SPOT_PIN, "spot registration changed")
