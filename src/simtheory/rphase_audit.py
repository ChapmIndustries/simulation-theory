"""Sample native transitions and separately committed expanded site claims.

The verifier pins a publication before obtaining an independent beacon.
Passing this check says nothing about unsampled outputs. The sidecar does
not change the orbit root, the law or the consensus header.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from hashlib import sha256

from . import ledger as L
from . import rphase_ledger as R
from .contracts.rational_phase_walk import BASE_Q, RationalPhaseWalk, Site, encode, tick_cap


@dataclass(frozen=True, slots=True)
class Pin:
    genesis_root: bytes
    length: int
    tip_hash: bytes
    publication: bytes


@dataclass(frozen=True, slots=True)
class Sample:
    height: int
    sites: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class Opening:
    parent: bytes
    vector: bytes


class SampleMismatch(L.InvalidBlock):
    def __init__(self, height: int, site: int):
        super().__init__(f"wrong cell at height {height}, index {site}")
        self.height = height
        self.site = site


def _digest(x: bytes) -> None:
    if type(x) is not bytes or len(x) != 32:
        raise L.InvalidBlock("expected a 32-byte commitment or beacon")


def _range(n: int, limit: int) -> None:
    if type(n) is not int or not 1 <= n <= limit:
        raise L.InvalidBlock("invalid sample or history size")


def cell(height: int, index: int, site: Site) -> bytes:
    """A record of the four ENWS numerator pairs in the child scale."""
    _range(height, tick_cap(BASE_Q))
    if type(index) is not int or not 0 <= index < 16:
        raise L.InvalidBlock("invalid site")
    if type(site) is not tuple or len(site) != 4 or any(type(z) is not tuple or len(z) != 2 for z in site):
        raise L.InvalidBlock("invalid site shape")
    payload = b"".join(encode(v) for pair in site for v in pair)
    return L.H(b"st-rp-cell", L.u64(height) + bytes([index]) + payload)


def expand(state: RationalPhaseWalk) -> bytes:
    """Publisher helper. The verifier only evaluates selected indices."""
    return b"".join(cell(state.t, i, state.site(i % 4, i // 4)) for i in range(16))


def row(child: L.Block, vector: bytes) -> bytes:
    R.check_header(child)
    if not child.height or type(vector) is not bytes or len(vector) != 512:
        raise L.InvalidBlock("bad cell vector")
    return L.H(b"st-rp-row", child.hash() + vector)


def commitment(tip_hash: bytes, rows: Sequence[bytes]) -> bytes:
    _digest(tip_hash)
    _range(len(rows), tick_cap(BASE_Q))
    for r in rows:
        _digest(r)
    return L.H(b"st-rp-pub", tip_hash + L.u64(len(rows)) + b"".join(rows))


def _pin(pin: Pin) -> None:
    if type(pin) is not Pin:
        raise L.InvalidBlock("missing anchors")
    _digest(pin.genesis_root)
    _range(pin.length, tick_cap(BASE_Q))
    _digest(pin.tip_hash)
    _digest(pin.publication)


def _choose(n: int, count: int, prefix: bytes) -> tuple[int, ...]:
    """Sparse Fisher-Yates. Discard the short top interval before taking residues."""
    swaps: dict[int, int] = {}
    counter = 0
    picks = []
    for remaining in range(n, n - count, -1):
        limit = (1 << 256) // remaining * remaining
        while True:
            word = sha256(prefix + L.u64(counter)).digest()
            counter += 1
            value = int.from_bytes(word, "big")
            if value < limit:
                break
        place = value % remaining
        picks.append(swaps.get(place, place))
        swaps[place] = swaps.get(remaining - 1, remaining - 1)
    return tuple(picks)


def draw(pin: Pin, beacon: bytes, m: int, k: int) -> tuple[Sample, ...]:
    _pin(pin)
    _digest(beacon)
    _range(m, pin.length)
    _range(k, 16)
    seed = pin.publication + beacon
    heights = sorted(1 + i for i in _choose(pin.length, m, b"AC-1/H" + seed))
    return tuple(Sample(h, _choose(16, k, b"AC-1/C" + seed + L.u64(h))) for h in heights)


def audit(
    genesis: bytes, headers: Sequence[L.Block], rows: Sequence[bytes], pin: Pin,
    beacon: bytes, m: int, k: int, fetch: Callable[[int], Opening],
) -> tuple[Sample, ...]:
    """Check the full path, then request only selected witnesses by child height.

    Headers and manifest are detached before any calls to the witness provider.
    The provider supplies the previous state and a row of 16 digest claims.
    Missing or malformed data cannot count as a successful audit.
    """
    _pin(pin)
    if len(headers) != pin.length + 1 or len(rows) != pin.length:
        raise L.InvalidBlock("wrong publication length")
    initial = R.read_genesis(genesis, pin.genesis_root)
    if pin.length > tick_cap(initial.Q):
        raise L.InvalidBlock("history longer than budget")
    manifest = tuple(rows)
    if len(manifest) != pin.length or commitment(pin.tip_hash, manifest) != pin.publication:
        raise L.InvalidBlock("unbound manifest")
    chain = []
    prev = R.genesis(initial)
    for i in range(pin.length + 1):
        header = headers[i]
        R.check_header(header)
        block = replace(header)
        if i == 0 and block != prev:
            raise L.InvalidBlock("unbound genesis")
        if i and (block.height != i or block.parent_hash != prev.hash()):
            raise L.InvalidBlock("disconnected header")
        chain.append(block)
        prev = block
    if prev.hash() != pin.tip_hash:
        raise L.InvalidBlock("unbound tip")
    plan = draw(pin, beacon, m, k)
    for sample in plan:
        h = sample.height
        try:
            witness = fetch(h)
        except (LookupError, OSError) as exc:
            raise L.InvalidBlock("missing opening") from exc
        if type(witness) is not Opening:
            raise L.InvalidBlock("invalid opening")
        parent, child = chain[h - 1], chain[h]
        vector = witness.vector
        if row(child, vector) != manifest[h - 1]:
            raise L.InvalidBlock("unbound cell vector")
        before = R.read_snapshot(witness.parent, parent)
        after = L.validate(before, parent, child)
        for i in sample.sites:
            expected = cell(h, i, after.site(i % 4, i // 4))
            if vector[32 * i:32 * (i + 1)] != expected:
                raise SampleMismatch(h, i)
    return plan
