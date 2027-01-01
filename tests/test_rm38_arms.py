"""RM-38. Compare every bond and exclusion to Python, including cold misses."""

from math import isqrt
from random import Random

import pytest

from experiments import thermal_no as r
from simtheory import hot_air as h
from simtheory import qct
from simtheory.contracts import reactive_bend as b
from simtheory.contracts.reactive_md import nitrogen as air
from tests.test_rm38_draw import _mt


class BondRNG(Random):
    def __init__(self, seed: int):
        super().__init__(seed)
        self.words = _mt(seed)

    def random(self) -> float:
        return (next(self.words) >> 11) / 2**53


def test_batch_validation() -> None:
    assert next(_mt(5489)) == 14514284786278117030
    for c, t, seed, n in ((1, 3000, 2, 0), (6, 3001, 2, 0), (-7, 3500, -1, 0), (7, 4500, 0, 65537)):
        with pytest.raises(ValueError):
            r.ia_arms(c, t, seed, (), n)
    with pytest.raises(ValueError, match="short"):
        r.ia_arms(6, 3000, 7, (h.L * 8)(), 1)


@pytest.mark.parametrize("t", (2500, 3000, 3500, 4500))
@pytest.mark.parametrize("c", r.HA_CASES)
def test_native_batch(t: int, c: int) -> None:
    if r.ia_arm_kernel() is None:
        pytest.skip("optional RM-38 batch kernel")
    seed, n = 123 * t + c, 64
    rng, bond = Random(seed), BondRNG(seed)
    sp = (qct.AIR_SPECIES if c > 0 else qct.REVERSE_AIR)[abs(c)]
    masses = tuple(air.MASS[e] for e in sp)
    kind, product = r.HA_KINDS[c]
    draws = (h.L * (9*n))(*(rng.randrange(-2**42, 2**42) if i % 2 else 0 for i in range(n) for _ in range(9)))
    arms = r.ia_arms(c, t, seed, draws, n, all_arms=True)
    masked = r.ia_arms(c, t, seed, draws, n)
    outcomes: set[bool] = set()
    for i in range(n):
        arm, pot, slope = r.ha_bond(bond, t, kind)
        assert tuple(arms[3*i:3*i+3]) == arm
        length = isqrt(b.dot(arm, arm))
        u = tuple((draws[k], draws[k+1], draws[k+2]) for k in range(9*i, 9*i+9, 3))
        v = r.ha_com(u, masses)
        kick = tuple(b.nearest(-slope * x, length << 12) for x in arm)
        e = ((pot << 19) * 1024 * h.BASE
             + sum(b.dot(q, q)*h.FACTOR[k] for q, k in zip(v, sp, strict=True))
             - b.dot(kick, kick)*(h.FACTOR[sp[1]] + h.FACTOR[sp[2]]))
        passed = 10**6 * e >= -(r.HA_DEPTH[product] + 100000) * air.DEN
        assert tuple(masked[3*i:3*i+3]) == (arm if passed else b.ZERO)
        outcomes.add(passed)
    assert outcomes == ({False, True} if c in (6, -7) else {True})
