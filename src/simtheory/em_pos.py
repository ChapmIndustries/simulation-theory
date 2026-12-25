"""Post-commit spot checks for LatticeEM. Full verification lives in em_ledger."""

from __future__ import annotations

from simtheory import em_ledger as EL
from simtheory import ledger as L
from simtheory import pos
from simtheory.contracts import lattice_em as em

DIAMOND = tuple((dx, dy) for dy in range(-2, 3) for dx in range(-2, 3) if abs(dx) + abs(dy) <= 2)


def recompute_cell(parent: em.EMState, c: pos.Cell) -> tuple[int, ...]:
    """One output in grid order, given a validated, trusted parent.

    Each incident donor reads its four neighbours to decide all its grants.
    Each required updated B reads only its own and adjacent old fields.
    Their combined inputs fit within two Manhattan hops. Lift the periodic
    diamond into scratch storage, even when separate offsets alias on a
    small torus. Only the centre is an output. Calling step() on this patch
    could falsely reject overflow or inactive momenta at artificial edges.
    """
    x, y = c
    patch = em.EMState.vacuum(5, 5, parent.ruleset)
    for src, dst in zip(parent.grids(), patch.grids(), strict=True):
        for dx, dy in DIAMOND:
            dst[2 + dy][2 + dx] = src[(y + dy) % parent.height][(x + dx) % parent.width]
    out = patch.copy()
    for i, j in ((2, 2), (1, 2), (2, 1)):
        out.bz[j][i] -= em.round_half_even_div(patch.curl_e(i, j), em.DEN)
    if parent.ruleset == em.RULESET_PLASMA:
        jx, jy = patch._plasma_current(out)
    else:
        jx, jy = patch._drift_current(out)
    out.ex[2][2] += out.bz[2][2] - out.bz[1][2] - jx[2][2]
    out.ey[2][2] += out.bz[2][1] - out.bz[2][2] - jy[2][2]
    result = tuple(g[2][2] for g in out.grids())
    if any(not L.I64_MIN <= v <= L.I64_MAX for v in result):
        raise L.InvalidBlock(f"EM cell overflow at {c}")
    return result


def spot_check(parent: em.EMState, parent_block: L.Block, block: L.Block,
               claimed: em.EMState, tile: int, beacon: bytes) -> int:
    """Return the checked region index or raise InvalidBlock on disagreement.

    Fix the tile size and block before revealing the verifier's fresh beacon.
    Right and top edge tiles are clipped. Sample tiles, not individual cells.
    The flat EM commitment has no cell opening, so binding the supplied snapshots
    and checking A1/A2 still scan the box. Only transition work is local. Errors
    outside the sampled tile may pass. Never use this alone to accept a block.
    """
    if type(tile) is not int or not 0 < tile <= L.U64_MAX:
        raise ValueError("tile side must be a positive u64")
    if type(beacon) is not bytes or len(beacon) != 32:
        raise ValueError("beacon must be 32 bytes")
    EL.check_claim(parent, parent_block, block, claimed)
    ch = pos.challenge(parent_block.hash(), [block.hash(), L.H(b"st-em-tile", L.u64(tile))], beacon)
    cols = (parent.width + tile - 1) // tile
    rows = (parent.height + tile - 1) // tile
    # Same row-major indexing as pos.regions, without building every tile.
    region = pos.pick_cells(ch, 0, cols * rows, 1)[0]
    x0, y0 = region % cols * tile, region // cols * tile
    grids = claimed.grids()
    for y in range(y0, min(y0 + tile, parent.height)):
        for x in range(x0, min(x0 + tile, parent.width)):
            if recompute_cell(parent, (x, y)) != tuple(g[y][x] for g in grids):
                raise L.InvalidBlock(f"EM spot mismatch in region {region} at {(x, y)}")
    return region
