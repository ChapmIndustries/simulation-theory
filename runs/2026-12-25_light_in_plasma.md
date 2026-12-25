# LatticeEM v0.3 | Light in a cold integer plasma | UB | 2026-12-25

**PASS.** Ten traveling waves met the frequency and direction predictions.
The same 16-tick source produced an oscillatory response on the dilute ring
and an evanescent response on the denser ring. In the denser plasma the
electric field amplitude at the drive frequency fell by a factor of e in
**1.62452628 cells**. The registered prediction was **1.62452625 cells**.

## What was fixed in advance

The source baseline was ChapmIndustries/simulation-theory at
`93e00cb7e85c28c54c7e22994297c171cf6225e2`. The entire local registration
`runs/2026-12-25_light_in_plasma_REGISTRATION.md` was written and hashed
before the UB simulations. Its SHA-256 was
`080f71f7a9c87c7fcbff66b20655bb854b86d6a304d124cb528dce85d3b6cd58`.
This is a local pre-run record without independent timestamping. The
runner checks these bytes before evolving a state. Keep LF endings,
including the final LF. No thresholds, initial data, sampling windows
or estimators changed. After the first pass the runner gained a check
for missing or duplicate cases and incorrect sample counts. The final
reruns reproduced the first output byte for byte.

## Freely traveling waves

On a 64 by 3 torus the spatial mode m means k = 2 pi m / 64 radians
per cell. N is the number of ions and the initial number of electrons
at each node. Multiplying N by four changes the restoring current. Each
row below uses the same initial fields and momenta at both densities.
The measured angular frequencies are in radians per tick.

| m | Predicted, N=2^28 | Measured, N=2^28 | Predicted, N=2^30 | Measured, N=2^30 |
|---:|---:|---:|---:|---:|
| 2 | 0.269341537381907 | 0.269341536411819 | 0.515195692820185 | 0.515195692272768 |
| 4 | 0.318456300456734 | 0.318456300139405 | 0.543372500407923 | 0.543372499613174 |
| 8 | 0.461182965692994 | 0.461182964090857 | 0.640534076763886 | 0.640534078144665 |
| 16 | 0.768793548991278 | 0.768793547313876 | 0.895664793857865 | 0.895664793608721 |
| 24 | 0.998012924213451 | 0.998012920123431 | 1.106019509568182 | 1.106019508851575 |

The largest absolute relative frequency error was 4.10e-9 against a
2e-5 limit. At m=24 and N=2^28, using the continuum expression instead
would overpredict the discrete frequency by about 20.7%. Even the
closest continuum value in the grid differs by about 0.18%. This
distinction matters for wavelengths of only a few cells.

The estimator gets a frequency from three successive samples of the
complex spatial Fourier coefficient, pooled across the record. A
standing wave could also pass that frequency test. The reverse/forward
amplitude ratio was at most 0.145071 (limit 0.20), and the smallest
signed rotation was 0.198513 (required above 0.10). These show the +x
component dominated throughout. This measures phase evolution. It
does not measure the speed of a localized packet.

## What changed at the cutoff

The drive was 0.392699081699 rad/tick. The predicted band edges were
0.250655662336 at low N and 0.505360510284 at high N. Both 48 by 3
rings started at rest. T is the complex electric amplitude at that
frequency divided by the amplitude of the applied field increment.
Column 24 is the point opposite the source. The quoted ratios below
are magnitudes.

| Quantity | Low N | High N | Registered requirement |
|---|---:|---:|---|
| Response at source | 0.68718860 | 1.19106012 | Included in profile |
| Column 8 divided by source column | 2.11747515 | 0.00726627 | Included in profile |
| Opposite response | 1.52837431 | 9.16154e-7 | Above 1 / below 1e-4 |
| Largest complex error over 48 columns | 6.17313e-7 | 1.55609e-8 | At most 2e-4 |

At high density the amplitude decreased at every step through column 8.
Fitting the logarithm at columns 1 through 8 gave relative length error
2.14e-8 (limit 0.002) and maximum absolute log residual 4.15e-7
(limit 0.005). A launch with no preloaded envelope and a freely fitted
intercept separates the length measurement from the prediction. The
separate complex comparison checks the scale and phase too.

At low density the two directions around the ring interfere. A response
larger than one is possible because the normalization is a field increment
per tick. It is not a fraction of incident power. At high density a finite
ring has a small tail arriving from each side. The test isolates the
drive harmonic with the registered taper. It neither requires every
instantaneous field at the far end to vanish nor rules out higher-frequency
startup waves. Two densities bracket the cutoff at one drive frequency.
They do not constitute a continuous scan of the band edge.

## Exact checks and energy

The 10 x 512 free steps plus 2 x 4096 driven steps give 13,312
transitions and 13,324 audited states including all 12 starts.
Every token total and local count, fixed ion grid, full Gauss residual,
decoded state and root agreed. The scalar and NumPy paths only shared
genesis and the source schedule during evolution. No grants were capped.
Full row equality was checked before using row zero to verify each
kick, both signed rounding remainders and the grant inferred from Ampere.
The integer shadow balance, including source work, held for all 13,300
adjacent pairs of transitions.

The largest free fractional shadow drift was 5.016976e-6. After subtracting
external work, the largest driven deviation divided by peak absolute H
was 1.920512e-6. Both limits were 0.001. The balances do not imply exact
constancy of energy under rounding. The result applies to the registered
amplitudes and durations, fixed ions and the linear transverse sector.
Velocity times the wave magnetic field is second order here. No magnetic
rotation was added.

## Reproduction

Use the pinned tree with the UB files applied, Python 3.11 or newer,
NumPy and pytest. From the repository root run

    PYTHONPATH=src python experiments/lattice_em_light_in_plasma.py > ub.stdout
    cat ub.stdout
    sha256sum ub.stdout

Each final value is the state root at tick 512 or 4096. Each roots_sha256
is SHA-256 over the concatenated raw 32-byte state roots in time order
for that run, including tick zero. Below is the complete runner output.

    registration_sha256=080f71f7a9c87c7fcbff66b20655bb854b86d6a304d124cb528dce85d3b6cd58
    N=268435456 mode=2
      target=0.269341537381907 measured=0.269341536411819 rel=-3.601701e-09 R=0.14507090 min_turn=0.19851279
      states=513 peak_drift=1.342101e-06 final=3b37fa45f90049a2499f117e8a594ac6ea743669a17e2fd8ac7d6edc8b4f7466
      roots_sha256=0bd7429deb5c546d6ddf547bb484c2e47abbef1bd4f6eaa252721866a6cdec73
    N=268435456 mode=4
      target=0.318456300456734 measured=0.318456300139405 rel=-9.964605e-10 R=0.07152657 min_turn=0.27131755
      states=513 peak_drift=1.103673e-06 final=71c7944fed4022b0deec3df3aecdfb9d5b2191d66cdf596c6c4f771333ade366
      roots_sha256=d2a513a0f8309a34e30b3a9286d928bf0f7fff34eaa503ce6f506334e6c3f1d3
    N=268435456 mode=8
      target=0.461182965692994 measured=0.461182964090857 rel=-3.473972e-09 R=0.04168483 min_turn=0.41201199
      states=513 peak_drift=1.663671e-06 final=059401731dbbe7bfc9e21751055a8bdb480eed3db44616fc1020491a2d81c06d
      roots_sha256=36f8a63e35a3f771af888acbaaa35fba13fb61efc0c67a742b92b998cc5b0319
    N=268435456 mode=16
      target=0.768793548991278 measured=0.768793547313876 rel=-2.181863e-09 R=0.03132821 min_turn=0.65532802
      states=513 peak_drift=2.861325e-06 final=cae72e0a9feabd2c837119babfc55a8461b6289e1b5c0804a149624f91ed5be6
      roots_sha256=58bfa3b10d995eb8d2fddbe1522d7ce6357640b3a17a94c3dbf87123f41cdb6e
    N=268435456 mode=24
      target=0.998012924213451 measured=0.998012920123431 rel=-4.098164e-09 R=0.01345598 min_turn=0.81790989
      states=513 peak_drift=5.016976e-06 final=be8675f80f8aa81c3dc846a04da97646362d6a003c9d419ca6e6fdfca142aba8
      roots_sha256=8647c7ca4e75fc5c9b1547c4a2ee3e03d77102d7a2e3659c62ac446cf48a4c39
    N=268435456 mode=drive
      |T0|=0.687188595394 |T8/T0|=2.11747515423 |T24|=1.52837430971 max_abs_err=6.1731299e-07
      states=4097 peak_drift=1.920512e-06 final=657ef414e67625d932a009c7db3fe535cb53cbd3f59900e497f45070196d4367
      roots_sha256=ed226972a6f1cd532324e1c6590d5aecf9f4a16d056c20340179477c6943c17a
    N=1073741824 mode=2
      target=0.515195692820185 measured=0.515195692272768 rel=-1.062543e-09 R=0.07426112 min_turn=0.57351277
      states=513 peak_drift=7.924833e-07 final=f575635292ce656df64a77cc812b0fd265a5caf5d851e8772394c00afc3e1d65
      roots_sha256=8790a5327387c8053367ce814cf17005e16c8a567a03c2322fe2f036c826805f
    N=1073741824 mode=4
      target=0.543372500407923 measured=0.543372499613174 rel=-1.462624e-09 R=0.11166325 min_turn=0.64631744
      states=513 peak_drift=1.484764e-06 final=57541d2a4155a4bc1827ca255150a30e1c07749c2a2d292d5a2883ffaf5e1ee4
      roots_sha256=94fae13f6b2929a42b6a97915edd038b76bf88c1dc88831af1adde7cd812ed86
    N=1073741824 mode=8
      target=0.640534076763886 measured=0.640534078144665 rel=+2.155668e-09 R=0.13578134 min_turn=0.78701119
      states=513 peak_drift=1.829974e-06 final=4c795811fd1f1dd8765743c1653e4669f661b0d064bb7272ac0d83ab68705a89
      roots_sha256=ebef15c0d1b5d67a7affa62075ce28633784731f7e5681d6abeb92ecec49e126
    N=1073741824 mode=16
      target=0.895664793857865 measured=0.895664793608721 rel=-2.781666e-10 R=0.13613014 min_turn=1.03032773
      states=513 peak_drift=3.077823e-06 final=07d0ebd111e25567f6ae65780cb7060a315f84c465256e6db2f650c1369ea42f
      roots_sha256=0475456424b69d73b5213230e624fafa6f7a3b61acbd6f2cb4819c3ff1397b3f
    N=1073741824 mode=24
      target=1.106019509568182 measured=1.106019508851575 rel=-6.479147e-10 R=0.14186729 min_turn=1.19290923
      states=513 peak_drift=4.224157e-06 final=6794bafe18dbbb0d5a263ee629db1ab137a357969aebce5b6bf3f5d4e142e0b6
      roots_sha256=e9a9ebd90dd26bc99dac37742b7ca730a9bdb808c1469996c1c580450a0b2f07
    N=1073741824 mode=drive
      |T0|=1.19106012437 |T8/T0|=0.0072662701819 |T24|=9.16153877647e-07 max_abs_err=1.5560946e-08
      length_target=1.624526248828019 length=1.624526283550 rel=+2.137367e-08 max_log_res=4.1542542e-07
      |T[0..8]| 1.19106012 0.643572692 0.3477455 0.18789942 0.101528822 0.0548596797 0.029642655 0.0160169934 0.00865456467
      states=4097 peak_drift=1.548508e-06 final=3bd9b768b384c0f0a277e510b0b8a5ecce81f7eb0e1caa959fb5bd4905f75598
      roots_sha256=dfa946b5e3dfcfd6de20311f0326c3df5adf2e40763e9d16899cdfc5de89c4da
    PASS 10 traveling modes + 2 drives, 13324 states, 13312 transitions
    A1 A2 grids roots kick rounding work=exact, limited grants=0

The stdout files matched under NumPy 2.3.5 and 1.26.4. The captured
checksums for the final two runs were

    219307d77105828741f99dc8ea765bd5f90429c7c3f953c0776f3220b7308ae2  final.out
    219307d77105828741f99dc8ea765bd5f90429c7c3f953c0776f3220b7308ae2  final126.out

### Independent one-row check

The following stand-alone replay uses row symmetry, rational rounding
and direct packing of the specified bytes without importing the contract
or runner. It regenerates the integer lookup tables from the registration.
For these data each donor spends at most its entire old count on one
vertical link and receives the same amount from the opposite link.
This reduction checks the registered trajectories only. The full engines
also test the 2D dynamics and allocation rule. With ub.stdout above, run

    python - <<'PY'
    import hashlib
    import math
    import re
    import struct
    from fractions import Fraction
    from pathlib import Path

    log = Path("ub.stdout").read_text()
    matches = re.findall(r"N=(\d+) mode=(\w+).*?final=([a-f0-9]{64})\s+roots_sha256=([a-f0-9]{64})", log, re.S)
    assert len(matches) == 12 and len({(r[0], r[1]) for r in matches}) == 12
    M, A = 2**32, 2**22
    q = [round(A * math.cos(math.tau * j / 64)) for j in range(64)]
    source = [round(A * math.sin(math.tau * j / 16)) for j in range(16)]
    count = 0
    for density, mode, final, trace in matches:
        N = int(density)
        m = 0 if mode == "drive" else int(mode)
        w, ticks = (64, 512) if m else (48, 4096)
        zero, ions = [0]*w, [N]*w
        e = [q[m*x % 64] for x in range(w)] if m else zero[:]
        p = [round(Fraction(v, 2)) + 2*q[(m*x-16) % 64] for x, v in enumerate(e)] if m else zero[:]
        b = [round(Fraction(e[(x+1) % w]-v+3*q[(m*x+m//2) % 64], 8))
             for x, v in enumerate(e)] if m else zero[:]
        digest = hashlib.sha256()
        for n in range(ticks + 1):
            planes = (zero, e, b, ions, ions, zero, p)
            packet = struct.pack("<4Q", 0x454D0002, w, 3, n)
            packet += b"".join(struct.pack(f"<{w}q", *row)*3 for row in planes)
            root = hashlib.blake2b(packet, digest_size=32, person=b"st-em-root").digest()
            digest.update(root)
            count += 1
            if n == ticks:
                break
            p = [p[x]-e[x] for x in range(w)]
            f = [round(Fraction(N*v, M)) for v in p]
            assert max(map(abs, f)) <= N
            b = [b[x]+round(Fraction(e[x]-e[(x+1) % w], 4)) for x in range(w)]
            e = [e[x]+b[x-1]-b[x]+f[x] for x in range(w)]
            if not m:
                e[0] += source[n % 16]
        assert (root.hex(), digest.hexdigest()) == (final, trace), (N, m)
    print(f"{len(matches)} final roots and {len(matches)} transcript digests matched ({count} states)")
    PY

Observed output

    12 final roots and 12 transcript digests matched (13324 states)

### Compatibility and tests

The two previous test files are byte-identical to the pinned copies.
Their SHA-256 values in the order shown are

    96c5cc33e29a3f730a3a52eac720057427ff2683eb3df0fdfe0698478bfefb2b  tests/test_lattice_em.py
    e92255e2b0375f3942f7829a5b4f6b451ffee76a569ad3d844c117aa00606726  tests/test_lattice_em_differential.py

Before applying UB, the two suites produced the following output with
pytest -q -s. The same command after applying UB follows it.

    .......................................scalar: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
    .arrays: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
    ...............
    55 passed in 10.71s

    .......................................scalar: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
    .arrays: 20 starts + 2000 steps, 0 differences, SHA-256 e354e2fe7bdb157fef10bc9083201f5dedad20e38626a288fbd82a18106d8c9a
    ...............
    55 passed in 15.92s

The unmodified v0.2 slab experiment also produced byte-identical stdout
before and after the change. Both SHA-256 values were
`dd753bf5bbc3014a34399918145d1c2c041bd25e8f3d865ddda351b977c9538b`.
Here are the two final roots from that output, in order N=2^28 then N=2^26.

      final_root=c88acfd7f3edf421d31a876beb464327b20d9c2161088f39daef23d13369dae4
      final_root=3ffa6bbb1510d671fbb49ed7e02c125eae9313c9f27b50cd5b65471ded344e0d

The targeted commands for the final three test files and static checks
were as follows. Run the pytest command once in each NumPy environment.

    export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
    python -m pytest -q tests/test_lattice_em.py tests/test_lattice_em_differential.py tests/test_lattice_em_light_in_plasma.py
    files="src/simtheory/contracts/lattice_em.py experiments/lattice_em_light_in_plasma.py tests/test_lattice_em_light_in_plasma.py"
    ruff check $files
    MYPYPATH=src mypy --explicit-package-bases $files

    Python 3.12.16
    pytest 9.2.0
    NumPy 2.3.5
    ........................................................................ [ 86%]
    ...........                                                              [100%]
    83 passed in 14.60s
    NumPy 1.26.4
    ........................................................................ [ 86%]
    ...........                                                              [100%]
    83 passed in 15.94s
    ruff 0.17.8
    All checks passed!
    mypy 2.5.0 (compiled: yes)
    Success: no issues found in 3 source files

The 28 added cases include the two orientations of an exact six-tick wave,
a local source front, nonzero Gauss residuals, wide arithmetic, rejected
overflow, the exact inhomogeneous difference equation, and failures for
a reversed wave, a phase error, hidden donor clipping and a missing case.
These counts cover the three LatticeEM test files, with no repository-wide
test claim. No hardware was used.
