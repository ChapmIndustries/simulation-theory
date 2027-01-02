"""Build and verify both registered 2D EM chains. Run with PYTHONPATH=src.

    python experiments/em_ledger_chain.py [--blocks 1000] [--output NEW_DIRECTORY]

The optional directory preserves binary genesis inputs and ASCII chains.
Trust a genesis root independently before using an untrusted chain file.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from simtheory import em_ledger as EL
from simtheory import em_pos as EP
from simtheory import ledger as L
from simtheory import verify_tool as V
from simtheory.contracts import lattice_em as em


def initial(law: int) -> em.EMState:
    state = em.EMState.vacuum(12, 10, law)
    density = 8 if law == em.RULESET_LATTICE_EM_V0 else em.MASS // 4
    for j in range(state.height):
        for i in range(state.width):
            state.pos[j][i] = state.neg[j][i] = density
            state.ex[j][i] = 4
    state.bz[5][6] = 128
    return state


def run(law: int, blocks: int, directory: Path) -> None:
    name = "drift" if law == em.RULESET_LATTICE_EM_V0 else "plasma"
    source = initial(law)
    anchor = source.state_root().hex()
    chain = EL.Chain.start(source)
    build_ns = spot_ns = 0
    sampled = set()
    for _ in range(blocks):
        parent, header = chain.world, chain.blocks[-1]
        start = perf_counter_ns()
        block = chain.advance()
        build_ns += perf_counter_ns() - start
        # Predictable demonstration schedule only. A live verifier needs fresh
        # randomness revealed after the worker fixes its commitment.
        beacon = L.H(b"st-em-demo", L.u64(block.height))
        start = perf_counter_ns()
        sampled.add(EP.spot_check(parent, header, block, chain.world, 2, beacon))
        spot_ns += perf_counter_ns() - start

    start = perf_counter_ns()
    final = EL.replay(source, chain.blocks)
    replay_ns = perf_counter_ns() - start
    if final != chain.world or final.tick != blocks:
        raise RuntimeError("replay did not recover the tip")
    genesis_path = directory / f"{name}.bin"
    text_path = directory / f"{name}.chain"
    genesis_path.write_bytes(EL.genesis_bytes(source))
    text_path.write_bytes("".join(V.format_block(b) + "\n" for b in chain.blocks).encode("ascii"))
    payload = text_path.read_bytes()
    start = perf_counter_ns()
    verdict = V.verdict(["--verify", "--em", str(genesis_path), anchor], payload)
    verifier_ns = perf_counter_ns() - start
    if verdict != (V.OK, f"ok {blocks}"):
        raise RuntimeError(f"chain text failed verification: {verdict}")
    print(f"{name} ruleset={law:#x} box=12x10 genesis={anchor}")
    print(f"successors={blocks} headers={len(chain.blocks)} verified={verdict[1]} "
          f"tokens={final.token_totals()} spot_checks={blocks} tiles_seen={len(sampled)}/30")
    print(f"state_root={final.state_root().hex()}")
    print(f"block_hash={chain.blocks[-1].hash().hex()}")
    print(f"ns/block build={build_ns // blocks} replay={replay_ns // blocks} "
          f"verify_text={verifier_ns // blocks} spot={spot_ns // blocks}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=int, default=1000)
    parser.add_argument("--output", type=Path, help="preserve inputs in a new directory")
    args = parser.parse_args()
    if args.blocks <= 0:
        parser.error("--blocks must be positive")
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        if args.output is not None:
            directory = args.output
            directory.mkdir(parents=True, exist_ok=False)
        # The tile sampler and fixture here are specific to the two 2D laws.
        for law in (em.RULESET_LATTICE_EM_V0, em.RULESET_PLASMA):
            run(law, args.blocks, directory)


if __name__ == "__main__":
    main()
