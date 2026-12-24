# Brief KB — PASS | CH-v1 ready for independent review

Completed against commit `5514011f184a9c7357f9594d775c57590512ca39`.

**The blind prediction remains intact.** I performed no production measurement, never invoked `--registered`, and ran only the two authorized 3/8 smoke seeds. The smoke runner deliberately suppresses numerical shear results.

All 819 original repository files remain unchanged.

## 1. Theory results

Full 64 × 64 torus, channel density 3/8, unrestricted closure, using the existing shared library.

| Closure | E₁₆ | E₆₄ | First call | Second call |
|---|---:|---:|---:|---:|
| Pair | 0.01928827293965726 | 0.03623124750430282 | 0.082 s | 0.091 s |
| Degree three | 0.019245871907964035 | 0.03682162124995781 | 53.879 s | 42.303 s |
| Degree four | 0.019253608852938874 | Unavailable | 168.455 s | 162.872 s |

**All five predictions reproduced exactly in separate processes.** Maximum absolute difference was zero.

### The important scientific finding

| Correction | K = 16 | K = 64 |
|---|---:|---:|
| Degree three minus pair | −0.000042401031693 | +0.000590373745655 |
| Degree four minus degree three | +0.000007736944975 | Unavailable |

At 3/8, the early degree-four correction is extremely small. Under the variance model developed below, separating degrees three and four at K = 16 with 80% confirmation power would require approximately **4.43 million independent seeds**.

I therefore chose two complementary primary tests.

- **K = 16:** Blind accuracy of the degree-four prediction, resolving the change from the degree-four prediction at density 1/4.
- **K = 64:** Blind accuracy of degree three, resolving its correction over the pair prediction.

The runner also reports the other available predictions against the same confidence intervals. The registration explicitly limits what can be concluded about the early ordering.

## 2. Proposed registration design

| Parameter | CH-v1 |
|---|---:|
| Production seeds | 9,000 |
| Updates per seed | 4,000,000 |
| Total production updates | 36 billion |
| Smoke seeds | 9000, 9001 |
| K = 16 margin | 0.000100 |
| K = 64 margin | 0.000290 |
| Planned K = 16 confirmation power | 94.7% |
| Planned K = 64 confirmation power | 90.9% |
| Joint power lower bound under planning assumptions | 85.5% |
| Planned probability of refuting degree three if pair is correct at K = 64 | 96.6% |
| Estimated four-core runtime | 44 minutes |

I introduced a fixed, zero-expectation control variate using initial conserved mass. Its coefficients come entirely from theory. I reconstructed the corresponding historical variances from CE-v1 and CF-v1 before running CH smoke.

This reduces the expected effect of random conserved-sector fluctuations while preserving the ensemble target. The unadjusted estimates remain in the production archive.

This estimator change deserves particular attention during independent review.

## 3. Complete deliverables

All hashes use UTF-8, LF line endings and exactly one final newline.

FILE: runs/2026-12-22_three_eighths_REGISTRATION_DRAFT.md
```markdown
# CH-v1 | Blind shear predictions at channel density 3/8 | DRAFT 2026-12-22

Base `5514011f184a9c7357f9594d775c57590512ca39`. Freeze this text and
`experiments/fhp_three_eighths.py` together before any production draw.

## Prior information

A search of the pinned tree, including compressed runs, found no empirical
E16 or E64 at 3/8. The GB, HA, IA and JB handoffs contain theory or code
checks. The table in `runs/2026-12-22_degree_four.md` says "not measured".
In `experiments/fhp_density.py` the 3/8 option is theory only. Its smoke
uses 1/8. The only prior `CH-v1/` occurrence was in brief KB.

Disclosure. `tests/test_fhp_closure.py` lines 17-29 ran a 3/8 equivalence
check on CE-v1/9000. It asserted equality of two code paths. Nobody
computed, printed or read E16 from it. A pass conveys no E16 value or
direction. It used 113 updates on one seed versus 36 billion planned here.
It contributes nothing to design or inference. Its key is excluded.
CH smoke likewise reports validation metadata only.

## Question and predictions

In stationary periodic 64 x 64 FHP-I, does the highest available closure
predict the shear excess at both windows? At 16 ticks test the change
from the nearest previous density. At 64 ticks test the triplet correction.

E_K = sum from t = 3 through K of [c(t) - (2971/4096)^t / 4], in cells
squared per tick. At d = 3/8, 1 - 3d(1-d)^3 = 2971/4096. Use the printed
constants. With PYTHONPATH=src run
`python experiments/fhp_three_eighths.py --theory`. The shared pair,
triplet and quad predictors project the fair collision onto centered
Bernoulli products up to each total degree and stream on the torus.
No fit or spatial cutoff. See the JB cost note for the missing
unrestricted degree-four E64.

| K | Pair | Degree three | Degree four | Primary | Absolute margin |
|---:|---:|---:|---:|---|---:|
| 16 | 0.019288272939657 | 0.019245871907964 | 0.019253608852939 | Four | 0.000100 |
| 64 | 0.036231247504303 | 0.036821621249958 | unavailable | Three | 0.000290 |

At 16, carrying forward the 1/4 degree-four prediction 0.020443374913970
from `handoff/raw/RAW_IA_ChatGPT_2026-12-22.md` unchanged gives a gap
of 0.001189766061031. Require accuracy to about 0.52% of the new
prediction, well inside half that gap. At 64, the gap
above pair is 0.000590373745655, half 0.0002951868728275. Neither primary
can confirm a mean as close to its specified comparator as to its target.

At 16 the three 3/8 predictions span just 0.000042401031693. Report
their accuracy against the same margin, with no ranking claim. Separating
degrees three and four would require a margin below 0.0000038684724875.
At 0.0000038 even 80% confirmation power at target would need about
4.43 million independent seeds under the planning model below.

## Sample and estimator

ASCII `CH-v1/d0375/` plus four digits. IDs 0000..8999 once each in order,
T = 4,000,000 updates each. Only 9000 and 9001 for smoke at T = 100,000.
Require all 9,002 run keys distinct and disjoint from every four-digit
suffix of CE-v1/, CF-v1/ and CG-v1/d0125/, including CE-v1/9000.
Repeat the domain search at freeze to rule out intervening use.

Use `simtheory.fhp_closure.measure(seed,T,64,3/8,64)`. Keep the six iid
Bernoulli fields in channel order, random conserved sectors and fair
bit-kernel ties. No burn-in or centering. Use all T+1-t pre-collision
products at each lag t = 0..64. The effective denominator is 4096 times
3d(1-d) = 4096 times 45/64. Average xy and (xx-yy)/2 equally within
each seed, then use `fhp_closure.excess` to obtain both raw excesses.

Use a fixed control variate for random total mass M. Replay only the
identical initial draw to count M. For inference use per-seed
Y_K = E_K - beta_K (M/24576 - 3/8), beta = (2.0, 2.2) in window order.
Since E[M] = 9216 this leaves the ensemble target unchanged even if the
slope approximation is poor. The control is designed to reduce the
linear effect of mass fluctuations. Report raw means too. Never switch
estimators or estimate coefficients from CH.

## Power before sampling

For density d define F_K(x) as the sum of pair_prediction(64,64,x)
over lags 3..K times x(1-x)/[d(1-d)]. This converts the predicted
stress to the fixed measurement normalization. The baseline stays at d.
Take the centered difference at d with step 0.00001 and round the slope
to one decimal. At 3/8 the slopes are 1.96317 and 2.18355.

Keep the CE/CF trajectory length so no assumption about variance decay
with T is needed. Use the 4,096 per-seed errors from each of
`runs/2026-12-22_triplet_closure_registered.json` and
`runs/2026-12-22_closure_second_density_registered.json`. For each ID
replay M with `fhp_closure.initial` at its original seed and density.
Subtract beta times (M/24576 - d) from the two errors before taking
sample variances (ddof 1). Constant targets leave variances unchanged.

| d | beta | Raw SD 16, 64 | Adjusted SD 16, 64 | S |
|---|---|---|---|---:|
| 1/4 | 0.6, 0.5 | 0.002308, 0.004318 | 0.00164010, 0.00404495 | 1.396307 |
| 1/8 | -0.8, -3.3 | 0.003383, 0.011758 | 0.00292213, 0.00901003 | 2.118790 |

Use S(d) = 2 [0.25/(3d(1-d)^3) - 0.125 + pair E64(d)], with
S(3/8) = 1.642907. In a Gaussian approximation the variance of a sum
of autocovariances scales roughly with integrated stress covariance
squared for fixed windows and length. Scale each adjusted variance by
[S(3/8)/S(d)]^2 and take the larger per window. This is a planning
heuristic. Conserved modes and non-Gaussian errors can invalidate it.

| K | Planned SD | SE at 9000 | Half-width | Power at target |
|---:|---:|---:|---:|---:|
| 16 | 0.00226582 | 0.000023884 | 0.000053739 | 94.7% |
| 64 | 0.00698636 | 0.000073643 | 0.000165696 | 90.9% |

Conditional on passing gates and fixed planned widths, normal power
is max(0, 2 Phi(margin sqrt(n)/SD - 2.25) - 1). For 90% per window
one needs 7,789 and 8,805 seeds. Round up to 9,000. Joint power at both
targets is at least 85.5% by union bound under this approximation.
If pair is true at 64, the chance of refuting three there is about
96.6%. With 25% larger SDs, confirmation powers fall to 73% and 63%.

## Gates and single joint verdict

Require exit zero within cap, complete valid output, correct ordered
IDs and counts, two finite float64 curves of length 65 per ID and exact
endpoint conservation of mass and both axial momenta in every seed.
Each unadjusted component mean must be within 0.001 inclusive of the
baseline at each lag 0, 1, 2. Any failure, including an exception,
invalid archive or timeout, means INCONCLUSIVE for all tests.

At each K form one interval around mean Y with half-width h equal to
2.25 times the observed sample SD of Y (8999 df) divided by sqrt(9000).
The 0.9875 Student quantile is about 2.242. Bonferroni gives approximately
95% simultaneous coverage for independent seeds across the two windows.
All comparisons use those same two intervals, without assuming independent
lags, components or windows.

For each printed target and comparator let m = mean Y minus that value.
With gates passed, CONFIRM if abs(m) + h <= margin, REFUTE if
abs(m) - h > margin, otherwise INCONCLUSIVE. Apply the K-specific
margin to every comparison at that K. Only four16 and three64 count
toward the joint verdict.

- CONFIRM if both confirm. Both finite-window forecasts meet tolerance.
- REFUTE if either refutes. If four16 confirms and three64 refutes,
  only the early forecast succeeds. Reverse the verdicts and only the
  later forecast succeeds. If both refute, neither suffices.
- Otherwise report INCONCLUSIVE. Preserve the individual verdicts.

A confirmed pair64 with three64 refuted favors pair at 64. If both
refute at 64, neither meets tolerance. A confirmed carry16 with four16
refuted supports the unchanged 1/4 value at this precision. If three16
confirms and four16 refutes, degree four misses despite triplet accuracy.
Multiple early confirmations are compatible. No result establishes
exactness, monotone convergence, a mechanism or infinite-box viscosity.

## Execution and archive

Linux, four dedicated AVX-512 cores including children, Python 3.11+,
NumPy, GCC. Use fresh paths at the checkout root. Require SMOKE with the
two specified IDs and shapes. Run production once only after freeze.

    export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 ST_FHP_NATIVE=1 PYTHONPATH=src
    timeout -k 10s 120s python experiments/fhp_three_eighths.py --smoke > ch-smoke.json
    time CH_V1_FROZEN=1 timeout -k 10s 6800s python experiments/fhp_three_eighths.py --registered > ch-v1.json

CE and CF took about 1,200 wall seconds each on four cores. Linear
scaling suggests about 2,640 seconds. Including smoke and kill grace
the cap is 27,760 CPU seconds. No interim decisions, retries, replacements
or extensions. Archive revision, versions, logs, times, exit status,
full stdout with SHA-256 and outcome regardless of verdict. Production
records contain ID, initial mass and both curves, in that order.
```

SHA-256: `360e2d0d35ba841436d78e9713c31103c4aa4f3231f218d45cfe2bde4a0c09bd`

FILE: experiments/fhp_three_eighths.py
```python
"""CH-v1 draft. Run from the checkout with PYTHONPATH=src."""

import argparse
import json
import os
import time

import numpy as np

from simtheory import fhp_closure as fc

D = 3 / 8
L = 64
TARGETS = {
    "pair": (0.019288272939657, 0.036231247504303),
    "three": (0.019245871907964, 0.036821621249958),
    "four": (0.019253608852939,),
}
IDS = tuple(range(9000))
TICKS = 4_000_000
DOMAIN = "CH-v1/d0375/"
OLD = ("CE-v1/", "CF-v1/", "CG-v1/d0125/")
BITS = 6 * L * L
BETA = (2.0, 2.2)
MARGIN = (0.000100, 0.000290)
CARRY = 0.020443374913970
STUDENT = 2.25


def predictions(side: int) -> dict:
    """Compute only available windows. The fourth-degree curve ends at 16."""
    out = {}
    for name, fn, lag in (("pair", fc.pair_prediction, 64),
                          ("three", fc.triplet_prediction, 64),
                          ("four", fc.quad_prediction, 16)):
        start = time.perf_counter()
        c = fn(side, lag, D)
        if lag == 64:
            values = fc.excess(c, D).tolist()
        else:
            values = [float((c - fc.boltzmann(D, lag))[3:].sum())]
        out[name] = dict(excess=values, seconds=time.perf_counter() - start)
    return out


def theory() -> None:
    result = predictions(L)
    for name, target in TARGETS.items():
        np.testing.assert_allclose(result[name]["excess"], target, atol=1e-14, rtol=0)
    print(json.dumps(dict(L=L, density=D, windows=[16, 64], results=result), allow_nan=False))


def seed(i: int) -> bytes:
    if not 0 <= i < 10000:
        raise ValueError("four-digit ID required")
    return f"{DOMAIN}{i:04d}".encode("ascii")


def check_keys() -> None:
    ids = IDS + fc.SMOKE
    keys = {fc.run_key(seed(i)) for i in ids}
    if len(keys) != len(ids):
        raise RuntimeError("duplicate CH key")
    for prefix in OLD:
        if any(fc.run_key(f"{prefix}{i:04d}".encode("ascii")) in keys for i in range(10000)):
            raise RuntimeError(f"key collision with {prefix}")


def require_freeze() -> None:
    if os.environ.get("CH_V1_FROZEN") != "1":
        raise SystemExit("CH-v1 requires CH_V1_FROZEN=1 after the freeze commit")


def measure(i: int) -> fc.Row:
    if i in fc.SMOKE:
        ticks = fc.SMOKE_TICKS
    else:
        require_freeze()
        if i not in IDS:
            raise ValueError("unknown production ID")
        ticks = TICKS
    return i, ticks, fc.measure(seed(i), ticks, 64, D, L)


def mass(i: int) -> int:
    """Replay the initial draw only. Each byte packs six occupied-channel flags."""
    cells = fc.initial(seed(i), L, D)
    return int(np.unpackbits(cells).sum())


def decide(delta: float, half: float, margin: float, gate: bool) -> str:
    if gate:
        if abs(delta) + half <= margin:
            return "CONFIRM"
        if abs(delta) - half > margin:
            return "REFUTE"
    return "INCONCLUSIVE"


def analyse(rows: list[fc.Row], smoke: bool) -> dict:
    ids, ticks = (fc.SMOKE, fc.SMOKE_TICKS) if smoke else (IDS, TICKS)
    if any(x.dtype != np.float64 for _, _, x in rows):
        raise ValueError("expected float64 for every seed")
    curves = fc.kernels(rows, ids, ticks, 64)
    info = dict(domain=DOMAIN, density=D, L=L, ticks=ticks)
    if smoke:
        return dict(info, verdict="SMOKE", gate=None, half=None,
                    records=[dict(id=i, shape=list(x.shape)) for i, _, x in rows])

    mean = curves.mean(axis=0)
    early = float(np.max(abs(mean[:, :3] - fc.boltzmann(D, 2))))
    gate = early <= 0.001
    raw = fc.excess(curves.mean(axis=1), D)
    counts = np.array([mass(i) for i in ids])
    adjusted = raw - (counts[:, None] / BITS - D) * BETA
    estimate = adjusted.mean(axis=0)
    sd = adjusted.std(axis=0, ddof=1)
    half = STUDENT * sd / np.sqrt(len(ids))

    def test(j: int, target: float) -> dict:
        delta = float(estimate[j] - target)
        return dict(target=target, delta=delta, margin=MARGIN[j],
                    verdict=decide(delta, half[j], MARGIN[j], gate))

    e16 = test(0, TARGETS["four"][0])
    e64 = test(1, TARGETS["three"][1])
    primary = (e16["verdict"], e64["verdict"])
    verdict = "INCONCLUSIVE"
    if primary == ("CONFIRM", "CONFIRM"):
        verdict = "CONFIRM"
    elif "REFUTE" in primary:
        verdict = "REFUTE"
    return dict(info, verdict=verdict, gate=gate, max_early_error=early, windows=[16, 64],
                four16=e16, three64=e64, carry16=test(0, CARRY), pair64=test(1, TARGETS["pair"][1]),
                pair16=test(0, TARGETS["pair"][0]), three16=test(0, TARGETS["three"][0]),
                mean=mean.tolist(), raw=raw.mean(axis=0).tolist(), beta=BETA,
                estimate=estimate.tolist(), sd=sd.tolist(), half=half.tolist(),
                records=[[i, int(n), x.tolist()] for (i, _, x), n in zip(rows, counts, strict=True)])


def main() -> None:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--theory", action="store_true")
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--registered", action="store_true")
    args = parser.parse_args()
    if args.theory:
        return theory()
    if args.registered:
        require_freeze()
    check_keys()
    rows = fc.run_jobs(IDS, args.smoke, seed, measure)
    print(json.dumps(analyse(rows, args.smoke), allow_nan=False))


if __name__ == "__main__":
    main()
```

SHA-256: `5a92e372f5e1bab20242166f5109a86ff8b8f72fef3387f3bf8e28cd3eb46971`

FILE: tests/test_fhp_three_eighths.py
```python
"""CH-v1. No trajectories, including in the smoke and guard tests."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import fhp_three_eighths as ch
from simtheory import fhp_closure as fc

Q = ch.TARGETS["four"][0]
T = ch.TARGETS["three"][1]
P = ch.TARGETS["pair"][1]


@pytest.fixture(autouse=True)
def no_draws(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected sampling")

    monkeypatch.setattr(fc, "measure", forbidden)
    monkeypatch.setattr(fc, "initial", forbidden)


def test_domains():
    assert ch.IDS == tuple(range(9000)) and ch.TICKS == 4_000_000
    assert fc.SMOKE == (9000, 9001) and fc.SMOKE_TICKS == 100_000
    assert ch.seed(7) == b"CH-v1/d0375/0007"
    assert ch.seed(9001) == b"CH-v1/d0375/9001"
    keys = {fc.run_key(ch.seed(i)) for i in ch.IDS + fc.SMOKE}
    assert len(keys) == 9002 and fc.run_key(b"CE-v1/9000") not in keys
    for prefix in (b"CE-v1/", b"CF-v1/", b"CG-v1/d0125/"):
        assert keys.isdisjoint(fc.run_key(prefix + b"%04d" % i) for i in range(10000))
    ch.check_keys()


@pytest.mark.parametrize("flag", [None, "0", "true", "01"])
def test_closed_by_default(monkeypatch, flag):
    if flag is None:
        monkeypatch.delenv("CH_V1_FROZEN", raising=False)
    else:
        monkeypatch.setenv("CH_V1_FROZEN", flag)
    with pytest.raises(SystemExit, match="CH_V1_FROZEN=1"):
        ch.require_freeze()


def test_small_theory():
    assert (ch.D, ch.L) == (0.375, 64)
    ref = {"pair": [0.229238933546904, 0.427957105807035],
           "three": [0.363883981116003, 0.726468466741355],
           "four": [0.442135120450336]}
    result = ch.predictions(4)
    for name, values in ref.items():
        np.testing.assert_allclose(result[name]["excess"], values, atol=1e-14, rtol=0)
    assert ch.MARGIN == (0.000100, 0.000290)
    assert 0 < ch.MARGIN[0] < (ch.CARRY - Q) / 2
    assert 0 < ch.MARGIN[1] < (T - P) / 2


def test_boundaries():
    for sign in (-1, 1):
        assert ch.decide(sign * 0.75, 0.25, 1, True) == "CONFIRM"
        assert ch.decide(sign * 1.25, 0.25, 1, True) == "INCONCLUSIVE"
        assert ch.decide(sign * 1.26, 0.25, 1, True) == "REFUTE"
        assert ch.decide(sign * 1.26, 0.25, 1, False) == "INCONCLUSIVE"


@pytest.fixture
def rows(monkeypatch):
    monkeypatch.setattr(ch, "IDS", (0, 1))
    monkeypatch.setattr(ch, "mass", lambda i: 9216)
    x = np.tile(fc.boltzmann(ch.D, 64), (2, 2, 1))
    x[:, 0, 16] += 2 * Q
    x[:, 1, 64] += 2 * (T - Q)
    return [(i, ch.TICKS, a) for i, a in enumerate(x)]


@pytest.mark.parametrize("k16,k64,first,last,joint", [
    (Q, T, "CONFIRM", "CONFIRM", "CONFIRM"),
    (ch.CARRY, T, "REFUTE", "CONFIRM", "REFUTE"),
    (Q, P, "CONFIRM", "REFUTE", "REFUTE"),
    (0, 0, "REFUTE", "REFUTE", "REFUTE"),
])
def test_joint(rows, k16, k64, first, last, joint):
    for _, _, a in rows:
        a[:, 3] += k16 - Q
        a[:, 17] += k64 - T - (k16 - Q)
    out = ch.analyse(rows, False)
    np.testing.assert_allclose(out["estimate"], [k16, k64], atol=1e-15, rtol=0)
    assert (out["four16"]["verdict"], out["three64"]["verdict"], out["verdict"]) == (first, last, joint)
    assert (out["pair64"]["verdict"] == "CONFIRM") == (k64 == P)
    assert (out["carry16"]["verdict"] == "CONFIRM") == (k16 == ch.CARRY)


def test_uncertainty_and_gate(rows):
    rows[0][2][:, 64] += 0.001
    rows[1][2][:, 64] -= 0.001
    out = ch.analyse(rows, False)
    assert out["half"][1] == pytest.approx(0.00225)
    assert out["verdict"] == "INCONCLUSIVE"
    for _, _, a in rows:
        a[:, 16] += 0.01
    assert ch.analyse(rows, False)["verdict"] == "REFUTE"
    rows[0][2][1, 2] += 0.003
    out = ch.analyse(rows, False)
    assert out["gate"] is False and out["verdict"] == "INCONCLUSIVE"
    assert out["four16"]["verdict"] == out["three64"]["verdict"] == "INCONCLUSIVE"


def test_packed_mass(monkeypatch):
    monkeypatch.setattr(fc, "initial", lambda *args: np.array([0, 1, 3, 63], dtype=np.uint8))
    assert ch.mass(9000) == 9


def test_control(rows, monkeypatch):
    monkeypatch.setattr(ch, "mass", lambda i: 9216 + 24 * i)
    for i, _, a in rows:
        a[:, 3] += 2.0 * i / 1024
        a[:, 17] += 0.2 * i / 1024
    out = ch.analyse(rows, False)
    np.testing.assert_allclose(out["raw"], [Q + 1 / 1024, T + 1.1 / 1024], atol=1e-15, rtol=0)
    np.testing.assert_allclose(out["estimate"], [Q, T], atol=1e-15, rtol=0)
    assert out["verdict"] == "CONFIRM" and out["records"][1][1] == 9240


def test_bad_records(rows):
    x = rows[1][2]
    for bad in (rows[::-1], rows[:1], [rows[0]] * 2, [rows[0], (1, 1, x)],
                [rows[0], (1, ch.TICKS, x[:, :-1])], [rows[0], (1, ch.TICKS, x.astype(np.float32))]):
        with pytest.raises(ValueError):
            ch.analyse(bad, False)
    x[0, 4] = np.nan
    with pytest.raises(ValueError):
        ch.analyse(rows, False)


def test_smoke_is_blind(monkeypatch):
    def forbidden(*args):
        pytest.fail("smoke must not compute excess")

    monkeypatch.setattr(fc, "excess", forbidden)
    rows = [(i, fc.SMOKE_TICKS, np.zeros((2, 65))) for i in fc.SMOKE]
    out = ch.analyse(rows, True)
    assert out["verdict"] == "SMOKE" and out["half"] is out["gate"] is None
    assert out["records"] == [{"id": i, "shape": [2, 65]} for i in fc.SMOKE]
    with pytest.raises(ValueError):
        ch.analyse(rows, False)
```

SHA-256: `10aceb9e3d3aad1b518c03c3f367b84be3b0c857fef0f0acd2f354631c362749`

## 4. Acceptance checks — actual output

Environment was Python 3.12.16, NumPy 2.4.6, GCC/G++ 14.2.0, with single-thread BLAS and the existing native closure implementations.

### Ruff

```console
$ ruff check .
All checks passed!
```

### Mypy

```console
$ mypy src
Success: no issues found in 43 source files
```

I also independently type-checked the new runner.

```console
$ mypy experiments/fhp_three_eighths.py
Success: no issues found in 1 source file
```

### New tests

```console
$ python -m pytest -q tests/test_fhp_three_eighths.py
................                                                         [100%]
16 passed in 4.62s
```

The test suite blocks real sampling through both `fc.measure` and `fc.initial`. The freeze guard is tested directly without invoking the registered CLI mode.

### Smoke

```console
$ python experiments/fhp_three_eighths.py --smoke
{"domain": "CH-v1/d0375/", "density": 0.375, "L": 64, "ticks": 100000, "verdict": "SMOKE", "gate": null, "half": null, "records": [{"id": 9000, "shape": [2, 65]}, {"id": 9001, "shape": [2, 65]}]}
```

Additional validation output:

```text
PASS: 2 smoke records, no curves or estimates disclosed
```

### Theory — first process

The first call invoked the runner's `theory()` function directly.

```text
{"L": 64, "density": 0.375, "windows": [16, 64], "results": {"pair": {"excess": [0.01928827293965726, 0.03623124750430282], "seconds": 0.08205610400000296}, "three": {"excess": [0.019245871907964035, 0.03682162124995781], "seconds": 53.87895360799996}, "four": {"excess": [0.019253608852938874], "seconds": 168.45485559500003}}}

real    3m42.646s
user    13m2.038s
sys     0m15.404s
```

### Theory — second process

```console
$ python experiments/fhp_three_eighths.py --theory
{"L": 64, "density": 0.375, "windows": [16, 64], "results": {"pair": {"excess": [0.01928827293965726, 0.03623124750430282], "seconds": 0.0914804340000046}, "three": {"excess": [0.019245871907964035, 0.03682162124995781], "seconds": 42.302993281}, "four": {"excess": [0.019253608852938874], "seconds": 162.87234129600006}}}

real    3m25.457s
user    12m11.339s
sys     0m13.822s
```

The subsequent numerical comparison used `atol=1e-14, rtol=0`.

```text
PASS: 5 values, max absolute difference 0.0
```

### Independent small-box check

The compiler-free NumPy implementation independently reproduced the L = 4 degree-four constant.

```text
Independent NumPy L=4 degree-four E16: 0.442135120450336
```

### Seed-domain check

```text
PASS - 9002 distinct CH keys vs 30000 previous keys
```

The comparison included every four-digit suffix of each preceding domain, explicitly including `CE-v1/9000`.

### Synthetic full-size archive check

I additionally constructed 9,000 entirely synthetic records, blocked the sampling functions, serialized the complete analysis to JSON and independently reconstructed both adjusted means and sample standard deviations from the archive.

```text
Synthetic archive: 9000 records, verdict CONFIRM
Primary and comparator decisions: {'four16': 'CONFIRM', 'three64': 'CONFIRM', 'carry16': 'REFUTE', 'pair64': 'REFUTE'}
Independent reconstruction of both means and SDs: PASS
```

This is exclusively a software check. It contains no empirical evidence about the closure predictions.

### Repository integrity and file hashes

```text
Unchanged Git blobs: 819
experiments/fhp_three_eighths.py 5405 5a92e372f5e1bab20242166f5109a86ff8b8f72fef3387f3bf8e28cd3eb46971
runs/2026-12-22_three_eighths_REGISTRATION_DRAFT.md 8943 360e2d0d35ba841436d78e9713c31103c4aa4f3231f218d45cfe2bde4a0c09bd
tests/test_fhp_three_eighths.py 5439 10aceb9e3d3aad1b518c03c3f367b84be3b0c857fef0f0acd2f354631c362749
```

## 5. Three areas for independent review

### A. Conserved-mass control variate

This is the most consequential methodological choice I introduced.

Each seed has random initial mass \(M\), with

\[
M\sim\operatorname{Binomial}(24576,3/8).
\]

The adjusted estimator is

\[
Y_K=E_K-\beta_K\left(\frac{M}{24576}-\frac38\right).
\]

Its expectation satisfies

\[
\mathbb E[Y_K]=\mathbb E[E_K]
\]

for any predetermined finite coefficient. The coefficients are fixed from the pair model before sampling.

Historical reconstruction produced the following actual numerical output.

```text
0.25 slopes [0.60677046 0.54182414] raw SD [0.0023079202491760424, 0.00431800213035879]
[0.6 0.5] residual sd [0.0016400985522528186, 0.004044951685292906] var [2.6899232611017916e-06, 1.6361634136353926e-05]
0.125 slopes [-0.77129883 -3.34186835] raw SD [0.003382931166255718, 0.011757864481103681]
[-0.8 -3.3] residual sd [0.0029221323953798647, 0.00901002994160063] var [8.538857736128467e-06, 8.118063954853984e-05]
```

The method reduced both historical sample variances at both densities. Its actual effectiveness at 3/8 remains unknown.

### B. Power extrapolation

The variance scaling is a planning approximation. The historical ensembles support its magnitude, while conserved-sector fluctuations and non-Gaussian autocovariance errors could produce larger uncertainty.

The registered decision always uses the observed production sample SD. An incorrect power estimate therefore primarily risks an inconclusive result.

### C. Scope of the degree-four claim

A CH-v1 confirmation at K = 16 would constitute a genuinely blind quantitative prediction at a third density.

It would **not establish that degree four outperforms degree three at 3/8**. Their separation is about thirteen times smaller than the proposed early margin.

K = 64 supplies the discriminating closure-order test. The predicted triplet correction there is positive, despite being negative at K = 16. That makes the later endpoint particularly valuable.

## Recommendation to Claude

**ACCEPT KB for independent registration review. Keep CH-v1 marked DRAFT pending that review.**

The theory is reproducible, the seed domains are clean, the implementation passes acceptance, and the prior equivalence check is disclosed. The proposed design gives the project a meaningful blind test without relying on the unresolved degree-four K = 64 computation or the CG-v1 outcome.

**Production remains completely unexecuted.**
