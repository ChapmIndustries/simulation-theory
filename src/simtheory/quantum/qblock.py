"""Quantum block: a measurement record that advances ledger state (CONTRACT_QuantumBlock_v0.1).

A four-site Schwinger region is classical at block boundaries: its state is one charge-neutral
basis index b. A block carries a measured histogram of the two-tick Schwinger circuit started
from the parent's b. A validator recomputes, with integers only, the exact reference distribution,
the acceptance predicate (section 8) and the successor state the histogram selects (section 9).
Without an admitted histogram there is no transition: the measurement is an input to the state
function, not a note beside it.

What a validator can NOT establish from these bytes is listed in section 11 of the contract: that
a quantum processor produced the histogram. At four sites a classical program can produce one too.

Choices where the contract left room (each marked "choice" below; decided by team, Chris may override):
- the model bytes behind model_digest, and the manifest layout behind manifest_digest;
- genesis is height 0 and the parent of block 1 is the genesis hash;
- a record with verdict FAIL decodes and verifies as a record but never advances a chain.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass, field, replace
from fractions import Fraction

from simtheory.contracts import schwinger as sw
from simtheory.ledger import H

SITES = 4
TICKS = 2
SHOTS = 4096
DENOMINATOR = 1_000_000
RECORD_LENGTH = 543
GENESIS_LENGTH = 137
VACUUM = 5
NEUTRAL: tuple[int, ...] = tuple(b for b in range(16) if b.bit_count() == 2)  # 3, 5, 6, 9, 10, 12
U32_MAX = (1 << 32) - 1
U64_MAX = (1 << 64) - 1

P_GENESIS, P_STATE, P_BLOCK, P_SELECT = b"st-qb-genesis", b"st-qb-state", b"st-qb-block", b"st-qb-select"
P_LOGICAL, P_EXECUTED, P_CALIB = b"st-qb-logical", b"st-qb-executed", b"st-qb-calib"
P_MODEL, P_MANIFEST = b"st-qb-model", b"st-qb-manifest"

_RECORD = struct.Struct("<4sI32sQ32s32s32s32s32s32s32s64s64sBI16IIQQQQB32sBI")
assert _RECORD.size == RECORD_LENGTH


class Reject(ValueError):
    """The record is not a valid advancing block of this chain."""


# -- physical model -----------------------------------------------------------------------------
def model_bytes() -> bytes:
    """choice: the bytes behind model_digest are the registered parameters, nothing else."""
    p = sw.Params()
    return b"QBMODEL1" + struct.pack("<IIIIIII", p.sites, *p.triple, p.hop, p.mass, p.field) + struct.pack("<I", TICKS)


def model_digest() -> bytes:
    return H(P_MODEL, model_bytes())


def charges(b: int) -> list[int]:
    return [((1 - 2 * ((b >> n) & 1)) + (1 if n % 2 == 0 else -1)) // 2 for n in range(SITES)]


def links(b: int) -> list[int]:
    return sw.links(b, SITES)


def state_bytes(b: int) -> bytes:
    if b not in NEUTRAL:
        raise Reject("state is not charge neutral")
    lk = links(b)
    q = charges(b)
    if sum(q) != 0 or any(lk[n] - (lk[n - 1] if n else 0) != q[n] for n in range(SITES - 1)) or -lk[-1] != q[-1]:
        raise Reject("Gauss constraint violated")  # cannot happen for a neutral b; kept as a guard
    return bytes([b, lk[0] + 2, lk[1] + 2, lk[2] + 2, 0])


def state_root(region_id: bytes, b: int) -> bytes:
    return H(P_STATE, region_id + state_bytes(b))


def reference_weights(basis: int) -> dict[int, int]:
    """Section 7: exact two-tick distribution from `basis`, quantised to DENOMINATOR by largest remainder."""
    if basis not in NEUTRAL:
        raise Reject("input state is not charge neutral")
    dist = sw.run(TICKS, sw.Params(), basis).distribution()
    if any(z not in NEUTRAL for z in dist) or sum(dist.values()) != 1:
        raise AssertionError("reference left the neutral sector")
    floors: dict[int, int] = {}
    rems: list[tuple[int, int, int]] = []  # (-remainder numerator scaled, basis) on a common denominator
    common = 1
    for p in dist.values():
        common = common * p.denominator // _gcd(common, p.denominator)
    for b in NEUTRAL:
        pb = dist.get(b, Fraction(0))
        num = pb.numerator * (common // pb.denominator) * DENOMINATOR
        floors[b] = num // common
        rems.append((-(num % common), b, 0))
    short = DENOMINATOR - sum(floors.values())
    for _, b, _ in sorted(rems)[:short]:
        floors[b] += 1
    return floors


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


# -- genesis and manifest -----------------------------------------------------------------------
@dataclass(frozen=True)
class Manifest:
    """choice: QBM1, u32 shots, u32 count, then per circuit u32 index, u8 input basis, 32-byte logical digest."""

    circuits: tuple[tuple[int, int, bytes], ...]
    shots: int = SHOTS

    def to_bytes(self) -> bytes:
        out = b"QBM1" + struct.pack("<II", self.shots, len(self.circuits))
        for index, basis, digest in self.circuits:
            if len(digest) != 32 or basis not in NEUTRAL or not 0 <= index <= U32_MAX:
                raise ValueError("bad manifest entry")
            out += struct.pack("<IB", index, basis) + digest
        if len({c[0] for c in self.circuits}) != len(self.circuits):
            raise ValueError("circuit index listed twice")
        return out

    def digest(self) -> bytes:
        return H(P_MANIFEST, self.to_bytes())

    def circuit(self, index: int) -> tuple[int, bytes] | None:
        for i, basis, digest in self.circuits:
            if i == index:
                return basis, digest
        return None


@dataclass(frozen=True)
class Genesis:
    seed: bytes
    manifest_digest: bytes
    region_id: bytes
    model_digest: bytes = field(default_factory=model_digest)

    def to_bytes(self) -> bytes:
        for x in (self.seed, self.manifest_digest, self.region_id, self.model_digest):
            if type(x) is not bytes or len(x) != 32:
                raise ValueError("genesis fields are 32 bytes each")
        out = (b"QBG1" + struct.pack("<I", 1) + self.seed + self.model_digest + self.manifest_digest
               + self.region_id + bytes([VACUUM]))
        assert len(out) == GENESIS_LENGTH
        return out

    def hash(self) -> bytes:
        return H(P_GENESIS, self.to_bytes())


# -- record -------------------------------------------------------------------------------------
def _pad(name: str) -> bytes:
    raw = name.encode("ascii")
    if not 1 <= len(raw) <= 64 or any(not 0x20 <= c <= 0x7E for c in raw):
        raise ValueError("identifier must be 1 to 64 printable ASCII characters")
    return raw + bytes(64 - len(raw))


def _unpad(raw: bytes) -> str:
    body = raw.rstrip(b"\x00")
    if not body or any(not 0x20 <= c <= 0x7E for c in body):
        raise Reject("identifier is empty, not printable ASCII, or has a zero byte inside")
    return body.decode("ascii")


@dataclass(frozen=True)
class Record:
    parent_hash: bytes
    height: int
    region_id: bytes
    parent_state_root: bytes
    model_digest: bytes
    manifest_digest: bytes
    logical_circuit_digest: bytes
    executed_circuit_digest: bytes
    calibration_digest: bytes
    backend_name: str
    job_id: str
    input_basis: int
    shots: int
    counts: tuple[int, ...]
    neutral_shots: int
    particle_sum: int
    field_energy_sum: int
    tv_numerator: int
    reference_denominator: int
    successor_basis: int
    successor_state_root: bytes
    verdict: int
    circuit_index: int

    def to_bytes(self) -> bytes:
        if len(self.counts) != 16:
            raise ValueError("counts has 16 entries")
        # Strict encoding (amendment QB-01): struct.pack would take True as 1 and would pad or
        # cut a digest of the wrong length, so both are refused here before packing.
        for name in ("height", "input_basis", "shots", "neutral_shots", "particle_sum",
                     "field_energy_sum", "tv_numerator", "reference_denominator",
                     "successor_basis", "verdict", "circuit_index"):
            if type(getattr(self, name)) is not int:
                raise ValueError(f"{name} must be an integer and not a boolean")
        for name in ("parent_hash", "region_id", "parent_state_root", "model_digest",
                     "manifest_digest", "logical_circuit_digest", "executed_circuit_digest",
                     "calibration_digest", "successor_state_root"):
            value = getattr(self, name)
            if type(value) is not bytes or len(value) != 32:
                raise ValueError(f"{name} must be exactly 32 bytes")
        if any(type(c) is not int for c in self.counts):
            raise ValueError("counts must be integers and not booleans")
        try:
            return _RECORD.pack(
                b"QBL1", 1, self.parent_hash, self.height, self.region_id, self.parent_state_root,
                self.model_digest, self.manifest_digest, self.logical_circuit_digest,
                self.executed_circuit_digest, self.calibration_digest, _pad(self.backend_name),
                _pad(self.job_id), self.input_basis, self.shots, *self.counts, self.neutral_shots,
                self.particle_sum, self.field_energy_sum, self.tv_numerator, self.reference_denominator,
                self.successor_basis, self.successor_state_root, self.verdict, self.circuit_index)
        except struct.error as e:  # out-of-range integers are refused, never truncated
            raise ValueError(str(e)) from e

    @classmethod
    def from_bytes(cls, data: bytes) -> Record:
        if type(data) is not bytes or len(data) != RECORD_LENGTH:
            raise Reject(f"a record is exactly {RECORD_LENGTH} bytes")
        f = _RECORD.unpack(data)
        if f[0] != b"QBL1" or f[1] != 1:
            raise Reject("unknown format tag or version")
        rec = cls(f[2], f[3], f[4], f[5], f[6], f[7], f[8], f[9], f[10], _unpad(f[11]), _unpad(f[12]),
                  f[13], f[14], tuple(f[15:31]), f[31], f[32], f[33], f[34], f[35], f[36], f[37], f[38], f[39])
        if rec.to_bytes() != data:
            raise Reject("record is not in canonical form")
        return rec

    def hash(self) -> bytes:
        return H(P_BLOCK, self.to_bytes())


# -- sections 8 and 9 ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Stats:
    shots: int      # S
    neutral: int    # M
    particles: int  # A
    energy: int     # B
    tv: int         # V
    passed: bool


def statistics(counts: tuple[int, ...], weights: dict[int, int]) -> Stats:
    if len(counts) != 16 or any(type(c) is not int or not 0 <= c <= U32_MAX for c in counts):
        raise Reject("counts are 16 unsigned 32-bit integers")
    d = DENOMINATOR
    s = sum(counts)
    m = sum(counts[b] for b in NEUTRAL)
    a = sum(counts[b] * sw.particles(b, SITES) for b in NEUTRAL)
    e = sum(counts[b] * sw.field_energy(b, SITES) for b in NEUTRAL)
    v = sum(abs(d * counts[b] - m * weights[b]) for b in NEUTRAL)
    a_ref = sum(weights[b] * sw.particles(b, SITES) for b in NEUTRAL)
    if max(s, m, a, e, v, 5 * v, 5 * abs(d * a - m * a_ref), m * d) > U64_MAX:
        raise Reject("statistic leaves unsigned 64 bits")
    passed = (s == SHOTS and m > 0 and 5 * m >= 4 * s and 5 * v <= m * d
              and 5 * abs(d * a - m * a_ref) <= m * d)
    return Stats(s, m, a, e, v, passed)


def select(genesis_hash: bytes, parent_hash: bytes, height: int, region_id: bytes,
           counts: tuple[int, ...]) -> int:
    """Section 9: the successor is the neutral state at residue r mod M of the cumulative neutral counts."""
    m = sum(counts[b] for b in NEUTRAL)
    if m <= 0:
        raise Reject("no neutral shots to select from")
    digest = H(P_SELECT, genesis_hash + parent_hash + struct.pack("<Q", height) + region_id)
    j = int.from_bytes(digest[:8], "little") % m
    run = 0
    for b in NEUTRAL:
        run += counts[b]
        if run > j:
            return b
    raise AssertionError("unreachable: cumulative count covers every residue")


# -- chain --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Sidecars:
    logical: bytes
    executed: bytes
    calibration: bytes


@dataclass(frozen=True)
class Chain:
    """State of one quantum region: where it is, and which provider receipts it has consumed."""

    genesis: Genesis
    manifest: Manifest
    basis: int = VACUUM
    height: int = 0
    tip: bytes = b""
    used: frozenset[tuple[str, str, int]] = frozenset()

    @classmethod
    def start(cls, genesis: Genesis, manifest: Manifest) -> Chain:
        if manifest.digest() != genesis.manifest_digest:
            raise Reject("manifest does not match the genesis commitment")
        if genesis.model_digest != model_digest():
            raise Reject("genesis commits another model")
        return cls(genesis, manifest, VACUUM, 0, genesis.hash())

    def state_root(self) -> bytes:
        return state_root(self.genesis.region_id, self.basis)

    def build(self, counts: tuple[int, ...], backend: str, job_id: str, circuit_index: int,
              side: Sidecars) -> Record:
        """The honest record for a measured histogram (the verdict may be FAIL)."""
        st = statistics(counts, reference_weights(self.basis))
        height = self.height + 1
        succ = select(self.genesis.hash(), self.tip, height, self.genesis.region_id, counts) if st.neutral else self.basis
        return Record(self.tip, height, self.genesis.region_id, self.state_root(), self.genesis.model_digest,
                      self.genesis.manifest_digest, H(P_LOGICAL, side.logical), H(P_EXECUTED, side.executed),
                      H(P_CALIB, side.calibration), backend, job_id, self.basis, st.shots, tuple(counts),
                      st.neutral, st.particles, st.energy, st.tv, DENOMINATOR, succ,
                      state_root(self.genesis.region_id, succ), 1 if st.passed else 0, circuit_index)

    def verify_record(self, data: bytes, side: Sidecars | None) -> Record:
        """Steps 1 to 11 and 13 to 17 of section 10: everything except the demand that the verdict is PASS."""
        rec = Record.from_bytes(data)
        g = self.genesis
        if rec.parent_hash != self.tip or rec.height != self.height + 1:
            raise Reject("wrong parent hash or height")
        if rec.region_id != g.region_id:
            raise Reject("wrong region")
        if rec.model_digest != g.model_digest or rec.manifest_digest != g.manifest_digest:
            raise Reject("model or manifest is not the approved one")
        if rec.parent_state_root != self.state_root():
            raise Reject("parent state root does not match the chain state")
        if rec.input_basis != self.basis:
            raise Reject("input basis is not the parent's state")
        entry = self.manifest.circuit(rec.circuit_index)
        if entry is None or entry[0] != rec.input_basis or entry[1] != rec.logical_circuit_digest:
            raise Reject("circuit is not the registered one for this input state")
        if side is None:
            raise Reject("sidecars missing: the record cannot be audited")
        if (H(P_LOGICAL, side.logical), H(P_EXECUTED, side.executed), H(P_CALIB, side.calibration)) != (
                rec.logical_circuit_digest, rec.executed_circuit_digest, rec.calibration_digest):
            raise Reject("a sidecar does not match its digest")
        if (rec.backend_name, rec.job_id, rec.circuit_index) in self.used:
            raise Reject("provider receipt already consumed in this chain")
        if rec.shots != self.manifest.shots or rec.reference_denominator != DENOMINATOR:
            raise Reject("wrong shot count or reference denominator")
        st = statistics(rec.counts, reference_weights(self.basis))
        if (rec.shots, rec.neutral_shots, rec.particle_sum, rec.field_energy_sum, rec.tv_numerator) != (
                st.shots, st.neutral, st.particles, st.energy, st.tv):
            raise Reject("a stored statistic differs from the recomputed one")
        if rec.verdict not in (0, 1) or bool(rec.verdict) != st.passed:
            raise Reject("stored verdict disagrees with the acceptance predicate")
        succ = select(g.hash(), self.tip, rec.height, g.region_id, rec.counts) if st.neutral else self.basis
        if rec.successor_basis != succ:
            raise Reject("successor is not the one the histogram selects")
        if rec.successor_state_root != state_root(g.region_id, succ):
            raise Reject("successor state root does not match the selected state")
        return rec

    def advance(self, data: bytes, side: Sidecars | None) -> Chain:
        """Section 10 in full: the new chain state, or Reject. The old state is never changed."""
        rec = self.verify_record(data, side)
        if rec.verdict != 1:
            raise Reject("verdict FAIL: kept in the archive, does not advance the chain")
        if rec.counts[rec.successor_basis] <= 0:
            raise Reject("selected state was never measured")
        return replace(self, basis=rec.successor_basis, height=rec.height, tip=rec.hash(),
                       used=self.used | {(rec.backend_name, rec.job_id, rec.circuit_index)})


def replay(genesis: Genesis, manifest: Manifest, blocks: list[tuple[bytes, Sidecars]]) -> Chain:
    chain = Chain.start(genesis, manifest)
    for data, side in blocks:
        chain = chain.advance(data, side)
    return chain


# -- synthetic histograms for fixtures (NOT hardware data) ----------------------------------------
def synthetic_counts(basis: int, seed: bytes, noise_per_mille: int = 0) -> tuple[int, ...]:
    """SHOTS draws from the quantised reference of `basis`; each draw is replaced by a uniform 4-bit word
    with probability noise_per_mille / 1000. Hash-derived, integers only. A stand-in for a device."""
    w = reference_weights(basis)
    counts = [0] * 16
    for i in range(SHOTS):
        d = H(b"st-qb-synth", seed + struct.pack("<BI", basis, i))
        if int.from_bytes(d[8:12], "little") % 1000 < noise_per_mille:
            counts[d[12] % 16] += 1
            continue
        r = int.from_bytes(d[:8], "little") % DENOMINATOR
        run = 0
        for b in NEUTRAL:
            run += w[b]
            if r < run:
                counts[b] += 1
                break
    return tuple(counts)
