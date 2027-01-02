"""The verify tool of SPEC_CORE_LEDGER section 10 on the Python reference ledger.

    python -m simtheory.verify_tool --verify [--forced K THRESHOLD] SEED_HEX W H A D [q,r;q,r;...] < chain

    python -m simtheory.verify_tool --verify --em GENESIS_FILE TRUSTED_ROOT_HEX < chain

    python -m simtheory.verify_tool --verify --coupled GENESIS_FILE TRUSTED_ROOT_HEX < chain

    python -m simtheory.verify_tool --verify --rphase GENESIS_FILE TRUSTED_ROOT_HEX < chain

    python -m simtheory.verify_tool --verify --radiate GENESIS_FILE TRUSTED_ROOT_HEX < chain

Field and walk chains use the same eight fields. For --em the genesis
ruleset selects the 2D or 3D layout. Supply the tick-zero
state root independently. Coupled rulesets prescribe identity streaming
with T=0. Pin a length and tip as well if truncation must be detected.

Standard output starts with "ok N" (exit status 0) or "reject N" (exit status 4); unusable arguments
give exit status 2. It recomputes every block from the arguments alone and trusts nothing in the chain
text. It shares no parsing code with the C and Go tools, so the three can be compared on the same
file of cases (tests/golden/tampered_chains_v0_1.json).
"""

from __future__ import annotations

import re
import sys
from dataclasses import replace
from pathlib import Path

from simtheory import forced_ledger as F
from simtheory import ledger as L

OK, REJECT, USAGE = 0, 4, 2

_DEC = re.compile(r"(0|-?[1-9][0-9]{0,19})\Z", re.ASCII)  # canonical: no "+", no leading zero, no "-0"
_HEX64 = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
_SEED = re.compile(r"[0-9a-fA-F]{64}\Z", re.ASCII)


class Unusable(Exception):
    """Arguments the tool cannot use (exit status 2)."""


def _dec(text: str, lo: int, hi: int) -> int | None:
    """A canonical decimal inside [lo, hi], or None."""
    if not _DEC.match(text):
        return None
    v = int(text)
    return v if lo <= v <= hi else None


def _arg(text: str, lo: int, hi: int, what: str) -> int:
    v = _dec(text, lo, hi)
    if v is None:
        raise Unusable(f"{what} must be a canonical decimal in {lo}..{hi}")
    return v


def parse_args(argv: list[str]) -> tuple[bytes, int, int, int, int, frozenset[tuple[int, int]], tuple[int, int] | None]:
    """(seed, W, Hgt, a, d, obstacles, (k, threshold) or None) from the arguments after the program name."""
    if not argv or argv[0] != "--verify":
        raise Unusable("this tool only verifies: the first argument must be --verify")
    args = list(argv[1:])
    force: tuple[int, int] | None = None
    if args and args[0] == "--forced":
        if len(args) < 3:
            raise Unusable("--forced needs K and THRESHOLD")
        force = (_arg(args[1], 0, 5, "K"), _arg(args[2], 0, F.THRESHOLD_MAX, "THRESHOLD"))
        args = args[3:]
    if args and args[0].startswith("--"):
        raise Unusable("unknown or repeated option, or options out of order (--verify, then --forced)")
    if len(args) not in (5, 6):
        raise Unusable("expected SEED_HEX W H A D [OBSTACLES]")
    if not _SEED.match(args[0]):
        raise Unusable("seed must be 64 hex digits")
    seed = bytes.fromhex(args[0])
    w = _arg(args[1], 4, L.MAX_SIDE, "W")
    h = _arg(args[2], 4, L.MAX_SIDE, "H")
    d = _arg(args[4], 1, L.U32_MAX, "D")
    a = _arg(args[3], 0, d, "A")
    obstacles: set[tuple[int, int]] = set()
    if len(args) == 6 and args[5]:
        for entry in args[5].split(";"):
            parts = entry.split(",")
            if len(parts) != 2:
                raise Unusable("obstacles are q,r;q,r;...")
            obstacles.add((_arg(parts[0], 0, w - 1, "obstacle q"), _arg(parts[1], 0, h - 1, "obstacle r")))
    return seed, w, h, a, d, frozenset(obstacles), force


def format_block(block: L.Block | F.ForcedBlock) -> str:
    """The chain-text line of a block, without the optional producer field."""
    fields = [block.height, block.hash().hex(), block.state_root.hex(), block.mass, *block.momentum,
              *block.obstacle_impulse]
    if isinstance(block, F.ForcedBlock):
        fields += [block.force_firings, *block.force_impulse]
    return " ".join(str(x) for x in fields)


def _parse_line(line: bytes, forced: bool) -> tuple[str, bytes] | None:
    """(the line without its producer field, producer) if the line is well formed, else None."""
    try:
        text = line.decode("ascii")
    except UnicodeDecodeError:
        return None
    fields = text.split(" ")
    n = 11 if forced else 8
    producer = L.ZERO32
    if len(fields) == n + 1 and fields[n].startswith("producer=") and _HEX64.match(fields[n][9:]):
        producer = bytes.fromhex(fields[n][9:])
        fields = fields[:n]
    if len(fields) != n or not _HEX64.match(fields[1]) or not _HEX64.match(fields[2]):
        return None
    ranges = [(0, L.U64_MAX), None, None, (0, L.U64_MAX)] + [(L.I64_MIN, L.I64_MAX)] * 4
    if forced:
        ranges += [(0, L.U64_MAX)] + [(L.I64_MIN, L.I64_MAX)] * 2
    for f, rng in zip(fields, ranges):
        if rng is not None and _dec(f, *rng) is None:
            return None
    return " ".join(fields), producer


def _field_verdict(mode: str, args: list[str], lines: list[bytes]) -> tuple[int, str]:
    from simtheory import coupled_ledger as CL
    from simtheory import em_ledger as EL
    from simtheory import rphase_ledger as RP
    from simtheory.contracts.rational_phase_walk import RationalPhaseWalk

    if len(args) != 2 or not _HEX64.match(args[1]):
        raise Unusable(f"{mode} needs GENESIS_FILE and a trusted lowercase 64-hex state root")
    try:
        path, root = Path(args[0]), bytes.fromhex(args[1])
        state: EL.State | CL.State | RationalPhaseWalk | RL.State
        if mode == "--radiate":
            try:
                from simtheory import radiate_ledger as RL
            except ModuleNotFoundError as exc:
                if exc.name != "numpy":
                    raise
                raise Unusable("--radiate requires NumPy") from exc
            with path.open("rb") as token:
                state = RL.read_genesis(token.read(RL.MAX_TOKEN + 1), root)
            block = RL.genesis(state)
        elif mode == "--rphase":
            state = RP.read_genesis(path.read_bytes(), root)
            block = RP.genesis(state)
        elif mode == "--coupled":
            state = CL.read_genesis(path.read_bytes(), root)
            block = CL.genesis(state)
        else:
            state = EL.read_genesis(path.read_bytes(), root)
            block = EL.genesis(state)
    except (OSError, ValueError, L.InvalidBlock) as e:
        name = mode[2:] if mode != "--em" else "EM"
        raise Unusable(f"unusable {name} genesis: {e}") from e
    if not lines:
        return REJECT, "reject 0"
    for n, line in enumerate(lines):
        parsed = _parse_line(line, False)
        if parsed is None or parsed[1] != L.ZERO32:
            return REJECT, f"reject {n}"
        if n:
            # The text omits the link and law. Derive both from accepted data.
            parent = block
            root = bytes.fromhex(parsed[0].split(" ")[2])
            block = replace(parent, parent_hash=parent.hash(), height=n, state_root=root)
            try:
                state = L.validate(state, parent, block)
            except L.InvalidBlock:
                return REJECT, f"reject {n}"
        if format_block(block) != parsed[0]:
            return REJECT, f"reject {n}"
    return OK, f"ok {len(lines) - 1}"


def verdict(argv: list[str], chain: bytes) -> tuple[int, str]:
    """(exit status, verdict line) for the arguments after the program name and the bytes on standard input."""
    lines = chain.split(b"\n")
    if lines[-1] == b"":
        lines.pop()  # the newline that ends the last line; a missing final newline is allowed
    if len(argv) >= 2 and argv[0] == "--verify" and argv[1] in ("--em", "--coupled", "--rphase", "--radiate"):
        return _field_verdict(argv[1], argv[2:], lines)
    seed, w, h, a, d, obstacles, force = parse_args(argv)
    if not lines:
        return REJECT, "reject 0"
    world = L.genesis_world(seed, w, h, a, d, obstacles)
    block: L.Block | F.ForcedBlock
    if force is None:
        block = L.block_for(world, None, (0, 0), L.genesis_params_hash(seed, w, h, a, d, obstacles))
    else:
        block = F.block_for(world, None, (0, 0), 0, *force, F.genesis_params_hash(seed, w, h, a, d, *force, obstacles))
    for n, line in enumerate(lines):
        if n:
            if isinstance(block, F.ForcedBlock):
                assert force is not None
                _, world, imp, fired = F.step(world, seed, block.height, *force)
                block = F.block_for(world, block, imp, fired, *force)
            else:
                _, world, imp = L.step(world, seed, block.height)
                block = L.block_for(world, block, imp)
        parsed = _parse_line(line, force is not None)
        if parsed is None or (n == 0 and parsed[1] != L.ZERO32):
            return REJECT, f"reject {n}"
        block = replace(block, producer=parsed[1])  # opaque, but bound by this hash and every later one
        if format_block(block) != parsed[0]:
            return REJECT, f"reject {n}"
    return OK, f"ok {len(lines) - 1}"


def main(argv: list[str] | None = None) -> int:
    try:
        status, line = verdict(sys.argv[1:] if argv is None else argv, sys.stdin.buffer.read())
    except Unusable as e:
        print(f"unusable arguments: {e}", file=sys.stderr)
        return USAGE
    print(line)
    return status


if __name__ == "__main__":
    sys.exit(main())
