"""ZC-1 A. Recommitted child claims, not corruptions under an honest fixed tip."""

from __future__ import annotations

from copy import copy
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
from typing import Any

from simtheory import coupled_audit as audit
from simtheory import coupled_ledger as CL
from simtheory import ledger as L
from simtheory.contracts.backreaction import BackreactingBlock
from simtheory.contracts.closed_system import ClosedBlock
from simtheory.contracts.quantum_walk_gauge import GaugeWalk, Links, Site
from simtheory.coupled_publication import Headers, prepare

PLAN = Path(__file__).resolve().parents[1] / "runs/2026-12-26_coupled_local_replay_REGISTRATION.md"
DIGEST = "0b50ea50b83e290b5d8f49b48e6c42832a0d12ce933786b4b63b4964a4fd8ff6"
TRIALS = 1024
SHEET = ("cell", "link", "face", "seam")
SINGLES = ("w_plus", "w_minus", "plasma", "support_x", "support_y")
RANDOM = ("plus", "minus", *SINGLES, "transfer", "residual")
CHANGED = {"cell": 1, "face": 2, "seam": 15, "plus": 1, "minus": 1}


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise RuntimeError(reason)


def bounds(p: Fraction, n: int = TRIALS) -> tuple[int, int]:
    """Invert two exact inclusive binomial tails, each at 1/2600."""
    if p == 1:
        return n, n
    if p == 0:
        return 0, 0
    a, b = p.numerator, p.denominator
    total = b**n
    mass = (b - a)**n
    left = 0
    accepted = []
    for j in range(n + 1):
        if min(left + mass, total - left) * 2600 >= total:
            accepted.append(j)
        left += mass
        mass = mass * (n - j) * a // ((j + 1) * (b - a))
    require(left == total, "binomial normalization")
    return min(accepted), max(accepted)


def digest(label: str) -> bytes:
    return sha256(("ZC-1/" + label).encode("ascii")).digest()


def _rotate(w: GaugeWalk, p: Site, d: int) -> GaugeWalk:
    changed = dict(w.cells)
    coin = list(changed[p])
    a, b = coin[d]
    require(bool(a or b), "selected empty amplitude")
    coin[d] = -b, a
    changed[p] = coin[0], coin[1], coin[2], coin[3]
    return replace(w, cells=changed)


def tamper(tip: CL.State, row: str, p: Site) -> tuple[CL.State, set[Site]]:
    """One detached claim. Bypass constructors only to submit invalid curl/totals."""
    x, y = p
    if isinstance(tip, BackreactingBlock):
        em, w = tip.em, tip.walk
        sites = {p}
        if row == "cell":
            em.bz[y][x] += 4
        else:
            require(row in ("link", "face", "seam"), "unknown link trial")
            if row == "seam":
                sites = {(x, j) for j in range(em.height)}
            ax = [list(r) for r in w.links.ax]
            for i, j in sites:
                ax[j][i] = (ax[j][i] + 1) % 4
            w = replace(w, links=Links(tuple(map(tuple, ax)), w.links.ay))
            if row == "link":
                bad = copy(tip)
                core = copy(tip._core)
                object.__setattr__(core, "walk", w)
                object.__setattr__(bad, "_core", core)
                return bad, sites
            if row == "face":
                em.bz[y][x] += 1
                em.bz[y - 1][x] -= 1
                sites.add((x, (y - 1) % em.height))
        return BackreactingBlock(em, w, tip.units, tip.background), sites

    if row in ("plus", "minus"):
        plus = _rotate(tip.plus, p, 0) if row == "plus" else tip.plus
        minus = _rotate(tip.minus, p, 2) if row == "minus" else tip.minus
        return ClosedBlock(tip.em, plus, minus, tip.units, tip.accounts, tip.origin), {p}
    a = tip.accounts
    if row in SINGLES:
        claim = copy(tip)
        object.__setattr__(claim, "accounts", replace(a, **{row: getattr(a, row) + 1}))
        return claim, set()
    if row == "transfer":
        a = replace(a, w_plus=a.w_plus + 1, w_minus=a.w_minus - 1)
    elif row == "residual":
        a = replace(a, w_minus=a.w_minus + 1, plasma=a.plasma - 1)
    else:
        raise ValueError("unknown trial")
    return ClosedBlock(tip.em, tip.plus, tip.minus, tip.units, a, tip.origin), set()


def reference_draw(child: L.Block, tip_hash: bytes, beacon: bytes, w: int, h: int, k: int) -> tuple[Site, ...]:
    """Independent small-box check of sparse sampling via a literal shrinking pool."""
    pool = [(x, y) for y in range(h) for x in range(w)]
    prefix = b"ZC-1/cones\0" + tip_hash + child.hash() + beacon
    counter = 0
    sites: list[Site] = []
    while len(sites) < k:
        word = sha256(prefix + counter.to_bytes(32, "little")).digest()
        counter += 1
        quotient, index = divmod(int.from_bytes(word, "big"), len(pool))
        if quotient == 2**256 // len(pool):
            continue
        sites.append(pool[index])
        pool[index] = pool[-1]
        pool.pop()
    return tuple(sites)


def trial(
    parent: CL.State, tip: CL.State, pair: Headers, row: str, i: int, w: int, h: int, k: int, log: Any,
) -> bool:
    label = f"{row}/{i}"
    index = int.from_bytes(digest("site/" + label), "big") % (w * h)
    fake, changed = tamper(tip, row, (index % w, index // w))
    child = replace(pair[1], state_root=fake.state_root())
    require(child.state_root != pair[1].state_root, "no edit " + label)
    committed = child.hash()
    beacon = digest(label)
    expected = reference_draw(child, committed, beacon, w, h, k)
    wrong = tuple(p for p in expected if p in changed)
    log.update(committed + beacon + bytes(x + w * y for x, y in expected))
    try:
        sample, = audit.audit((parent, fake), (pair[0], child), committed, beacon, k, start=pair[0].height)
    except audit.AccountMismatch:
        require(row in ("transfer", "residual"), "unexpected work failure " + label)
        return True
    except audit.SampleMismatch as exc:
        require(row in CHANGED and bool(wrong) and exc.wrong == wrong, "wrong detection " + label)
        sample = exc.sample
        caught = True
    except L.InvalidBlock as exc:
        reason = str(exc)
        require((row == "link" and "link curl disagrees" in reason)
                or (row in SINGLES and "energy or momentum mismatch" in reason), f"{label} {reason}")
        return True
    else:
        require(row in CHANGED and not wrong, "missed detectable tamper " + label)
        caught = False
    require(len(changed) == CHANGED[row] and sample.centers == expected, "sample mismatch " + label)
    return caught


def run(name: str, k: int, rows: tuple[str, ...]) -> None:
    states, headers = prepare(name)
    em = states[0].em
    w, h = em.width, em.height
    n = w * h
    pin = headers[-1].hash()
    beacon = digest("honest/" + name)
    reports = audit.audit(states, headers, pin, beacon, k)
    require(len(reports) == len(headers) - 1, "incomplete audit")
    for sample, child in zip(reports, headers[1:], strict=True):
        require(sample.height == child.height and sample.centers == reference_draw(child, pin, beacon, w, h, k),
                "honest challenge mismatch")
    print(f"{name} honest={len(reports)} N={n} k={k} centers={k*len(reports)} inputs={sum(s.input_cells for s in reports)}")
    for row in rows:
        d = CHANGED.get(row)
        p = Fraction(1) if d is None else 1 - Fraction(comb(n - d, k), comb(n, k))
        low, high = bounds(p)
        log = sha256()
        hits = sum(trial(states[-2], states[-1], headers[-2:], row, i, w, h, k, log) for i in range(TRIALS))
        print(f"{row} p={p} hits={hits}/{TRIALS} gate={low}..{high} challenges={log.hexdigest()}")
        require(low <= hits <= high, "binomial gate " + row)
    require(states[-1].state_root() == headers[-1].state_root, "modified fixture")


def main() -> None:
    require(sha256(PLAN.read_bytes()).hexdigest() == DIGEST, "ZC-1 registration digest")
    print("ZC-1 registration SHA-256", DIGEST)
    run("packet", 15, ())
    run("charged", 15, ())
    run("sheet", 15, SHEET)
    run("random", 7, RANDOM)
    print("PASS 2206 honest transitions | 13 rows | 13312 tamper trials | exact gates")


if __name__ == "__main__":
    main()
