"""Source verification, launch and integer comparison for the XB-8 reference audit."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np

from simtheory import walk_crossed8 as original
from simtheory.contracts import walk_crossed as law

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "runs/2026-12-27_FB_cleanroom_REGISTRATION.md": "d1678a86ff495141faa5a477dd8bb8bbdebf1e103163c40b3d17cd72ba162799",
    "impl/walk_crossed_ref.py": "82edee0a66d6aa60f156025ed07558bf44f99a6ee25ef21e788f92a4f66dd3e3",
    "runs/2026-12-27_walk_crossed8_REGISTRATION.md": "eaf6f44c8177d5f5db7c05c57292d96006c49522c2c323bae30ef8d255e228b4",
    "src/simtheory/contracts/walk_crossed.py": "5a215de67c02f72b3d664a9ab1b2aa7d80323b2435ef29e520df6b5b35fcc827",
    # Pin the relocated XB-8 launch implementation, not the CLI wrapper.
    "src/simtheory/walk_crossed8.py": "547bc0abdafc65e4bded71607e7ce83829ee59bc3d447d25eeb1dc0e9221c25a",
}


def verify(ref):
    for name, digest in PINS.items():
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"pin mismatch {name}")
    for module, path in (
        (ref, "impl/walk_crossed_ref.py"),
        (law, "src/simtheory/contracts/walk_crossed.py"),
        (original, "src/simtheory/walk_crossed8.py"),
    ):
        if module.__file__ is None or Path(module.__file__).resolve() != ROOT / path:
            raise ValueError(f"unexpected module {path}")
    original.freeze()
    if tuple((c.L, c.e, c.b) for c in ref.CASES) != original.CASES or len(set(ref.CASES)) != 9:
        raise ValueError("case table changed")


@dataclass(frozen=True)
class Delta:
    compared: int
    unequal: int
    first: str = ""


def compare(n, state, array):
    """Visit each (Y,X,slot,k) exactly once. Count *all* bad entries on a bad slice."""
    if type(array) is not np.ndarray or array.dtype != object or array.shape != (4, n, n, 128):
        raise ValueError("production layout")
    if type(state) is not dict or len(state) != n * n:
        raise ValueError("reference layout")
    compared = unequal = 0
    first = ""
    for row in range(n):
        y = row - n // 2
        for col in range(n):
            x = col - n // 2
            cell = state[x, y]
            if type(cell) is not tuple or len(cell) != 4:
                raise ValueError("channel count")
            for d, a in enumerate(cell):
                b = tuple(array[d, row, col].tolist())
                if type(a) is not tuple or len(a) != 128:
                    raise ValueError("power count")
                if set(map(type, a)) != {int} or set(map(type, b)) != {int}:
                    raise TypeError("expected unbounded Python integers")
                compared += len(a)
                if a != b:
                    for k, (u, v) in enumerate(zip(a, b, strict=True)):
                        if u != v:
                            unequal += 1
                            if not first:
                                first = f"X={x} Y={y} slot={'ENWS'[d]} k={k} ref={u} prod={v}"
    return Delta(compared, unequal, first)


def production(case):
    """The original runner creates B by applying the production frame at launch only."""
    wa, wb = (law.Crossed(case.L, case.e, case.b, g) for g in (0, 1))
    a = original.launch(wa)
    return {"A": (wa, a), "B": (wb, wa.frame()(a))}
