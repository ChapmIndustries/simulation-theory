"""YC-1 chain fixtures. Header authentication and reference evolution are separate."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

from . import coupled_ledger as CL
from . import ledger as L

_DATA = Path(__file__).resolve().parents[2] / "runs/2026-12-26_coupled_ledger"
# YC-1 published receipt. Pin the entire manifest, including the chain and binary
# genesis digests. The submitted chain cannot select its own trust anchor.
_RECEIPT = "bd3ea06ebc643b6852b794458402e0ef98474c4b6076f9bb0cab3cec0edbd5f4"
Headers = tuple[L.Block, ...]


def bind(headers: Sequence[L.Block], tip_hash: bytes) -> Headers:
    """Authenticate a contiguous range ending at an independently fixed header hash.

    A suffix may start after genesis. Check the returned heights against the
    intended interval. This proves membership only, without stepping any state.
    """
    if type(tip_hash) is not bytes or len(tip_hash) != 32:
        raise L.InvalidBlock("expected a 32-byte header hash")
    bound: list[L.Block] = []
    for supplied in headers:
        CL.check_header(supplied)
        h = replace(supplied)
        if bound:
            p = bound[-1]
            if h.height != p.height + 1 or h.ruleset != p.ruleset or h.parent_hash != p.hash():
                raise L.InvalidBlock("disconnected coupled range")
        elif not h.height and h.parent_hash != L.H(b"st-cb-genesis", L.u32(h.ruleset) + h.state_root):
            raise L.InvalidBlock("bad coupled genesis link")
        bound.append(h)
    if not bound or bound[-1].hash() != tip_hash:
        raise L.InvalidBlock("wrong coupled tip")
    return tuple(bound)


def load(name: str) -> tuple[CL.State, Headers]:
    """Read one pinned publication, reconstructing its headers without evolution."""
    from .verify_tool import format_block

    if type(name) is not str or name not in ("packet", "charged", "sheet", "random"):
        raise L.InvalidBlock("unknown YC publication")
    receipt = (_DATA / "stdout.txt").read_bytes()
    if sha256(receipt).hexdigest() != _RECEIPT:
        raise L.InvalidBlock("untrusted YC receipt")
    text = receipt.decode("ascii")
    meta, end, digests = text[text.index(f"\n{name} law=") + 1:].splitlines()[:3]
    try:
        raw = bytes.fromhex((_DATA / f"{name}.hex").read_text(encoding="ascii"))
    except ValueError as exc:
        raise L.InvalidBlock("malformed YC genesis") from exc
    stream = (_DATA / f"{name}.chain").read_bytes()
    if digests != f"sha256 bin={sha256(raw).hexdigest()} chain={sha256(stream).hexdigest()}":
        raise L.InvalidBlock("wrong YC fixture digest")
    initial = CL.read_genesis(raw, bytes.fromhex(meta.split("genesis=")[1]))
    genesis = CL.genesis(initial)
    if meta != f"{name} law={genesis.ruleset:#x} genesis={genesis.state_root.hex()}":
        raise L.InvalidBlock("wrong YC genesis")
    headers = [genesis]
    for height, line in enumerate(stream.decode("ascii").splitlines()):
        if height:
            root = bytes.fromhex(line.split(" ")[2])
            headers.append(replace(genesis, parent_hash=headers[-1].hash(), height=height, state_root=root))
        if line != format_block(headers[-1]):
            raise L.InvalidBlock(f"YC header mismatch at {height}")
    tip = headers[-1]
    pin = end.split("hash=")[1]
    if end != f"ok {tip.height} tip={tip.state_root.hex()} hash={pin}":
        raise L.InvalidBlock("wrong YC terminal state or length")
    return initial, bind(headers, bytes.fromhex(pin))


def prepare(name: str) -> tuple[tuple[CL.State, ...], Headers]:
    """Offline reference only. Retain every snapshot, including genesis at index 0."""
    initial, headers = load(name)
    states = [initial]
    for parent, child in zip(headers[:-1], headers[1:], strict=True):
        states.append(CL.validate(states[-1], parent, child))
    return tuple(states), headers
