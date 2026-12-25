# WC · Independent LatticeEM v0.4 replay · 25 December 2026

**PASS.** The two engines produced identical 32-byte roots, headers and eight
planes at all 9,757 primary checkpoints. The two exact energy calculations
also agreed term by term on each of 8,205 transitions. No accepted state
diverged. No random input was discarded, retried or counted as an expected
failure.

| Population | Starts | Transitions | Roots including starts | Differences |
|---|---:|---:|---:|---:|
| Seeded random boxes | 1,536 | 4,608 | 6,144 | 0 |
| C1–C5, U1–U7, F1–F2 | 14 | 3,584 | 3,598 | 0 |
| D1 and D2 | 2 | 13 | 15 | 0 |
| Total | 1,552 | 8,205 | 9,757 | 0 |

Counts exclude directed checks, internal replays and repeat executions.
Agreement here concerns this discrete law on the stated corpus. The WC
run did not re-estimate mode frequencies, repeat the VA release decision
or run the full repository suite. Matching implementations can share a
specification error.

## Clean-room record

The request points to 6b8edc2 and the brief names 58210bb, PR 110. I
fetched the brief at 6b8edc2, read AGENTS.md first among project inputs,
then used the v0.4 contract and earlier v0.1–v0.3 EM contract texts. I
applied the brief's narrower reading boundary to the general project
instructions. I did not read prior handoffs, project examples in source,
the project test suite, measurement code, a previous run report, broader
Drive specs or the changelog. The contract's own worked examples were
available from the start.

Before inspecting the comparison code or registration I wrote the whole
standard-library engine, ran both §6 examples, checked signed equations
and exact shadow balance on 80 small nonuniform boxes for three steps
each, and reproduced the radius-four witness. I made the file read-only
and recorded its digest locally at 2026-12-25T17:13:55Z. I reported that
digest in the conversation before requesting the comparison files. The
time is from the execution host. It has no independent timestamp authority.
The shipped engine still has the same digest.

After freezing I loaded the registration and project module plus its
required lattice_em.py import. I used individual GitHub blobs in a minimal
source tree. AGENTS.md, the v0.4 contract, both Python modules and the
registration were byte-identical at the two refs. I ran the 6b8edc2
copies once per test execution. The two ref names do not count as
independent implementations.

| Input or artifact | SHA-256 of exact bytes |
|---|---|
| WC brief at 6b8edc2 | aeea9858a1390aa39ba91ac8eb457d8f87bd6acbc6489dc554c60e8572d4cb7b |
| docs/contracts/CONTRACT_LatticeEM_v0.4.md | b663dc64d8514201b73881d159442b5d298e200f3d3d707df471e9ff7061c1d5 |
| impl/lattice_em_magnetized_ref.py, before and after comparison | e7c97af87c58145d1f801a80c4e9943204c405a6cda16b2afe4a5fb13a7ce6a3 |
| src/simtheory/contracts/lattice_em_magnetized.py | 2a0ad15b8ca39ce2112a146653f3274c66d6d552a6c9b9e6ed79492b77d14049 |
| src/simtheory/contracts/lattice_em.py | 84973ba0e2a19199d92a32298be51e80d733c3f477e6c70c51930be283ccb047 |
| runs/2026-12-25_magnetized_plasma_REGISTRATION.md | c60179eab047fe434b095cdb10d3919d34d4507a1b3f4d4c62d56e8ac6942755 |
| tests/test_magnetized_differential.py | e091404177ca6af5d9b151b37a4adc65adbaae44ca5b8fbe21c748bda138fd5e |

## What was computed independently

I solved for the outgoing pair directly. Before a common cancellation,
set a=4M Nx, b=4M Ny and k=b8 min(Nx,Ny). The signed equations give

    [ a   k ] [ q x' ]   [ a(X-q Ex) - kY ]
    [-k   b ] [ q y' ] = [ b(Y-q Ey) + kX ].

Divide a,b,k by their gcd before forming the two right-hand sides R,S.
The primitive result comes from (bR-kS, kR+aS, q(ab+k²)). Closed links
and a zero sample use the direct electric branch. The project solves
through the midpoint. The reference uses coordinate maps for signed grants
and packs fixed-width planes one row at a time. Neither its transition
nor its codec imports project helpers. Fractions appear only in diagnostics.

The test builds two disjoint sets of grids from the same initial values.
Each engine advances its own predecessor at every step. The test checks
unchanged input roots, raw digest bytes, header values and every plane.
It applies both block audits, compares H before and after and compares
each exact contribution from Faraday rounding, grant error and circuit
work. The reference audit also checks the signed equations, pair work,
local transport, token totals, full Gauss grid and replay root.

## Reproduce

From the repository root with Python 3.11+ and pytest installed, place
the two Python files at the paths above. Preserve the registration's LF
bytes. Run

    PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q -s tests/test_magnetized_differential.py

Observed on Linux x86-64, CPython 3.12.16 and pytest 9.2.0

    18 passed in 32.48s

The REG records give steps, capped requests, maximum scale bits, label,
final root and trajectory digest. RAND gives kind, first seed, cases,
roots, capped requests and digest. Pytest may prefix a progress dot.
The test has no network, hardware, random resampling or registration write.
The isolated Ruff 0.17.8 E4/E7/E9/F/I checks passed. Its broader default
also suggested collections.abc.Iterator in place of typing.Iterator
(UP035). I retained the working pre-comparison bytes.

## Seeded random corpus

Each kind used 192 consecutive integer seeds starting at the listed value.
Each seed initializes a fresh random.Random and a 3–7 by 3–6 torus. The
three steps following each start give 768 checkpoints per kind. There
were 1,536 distinct starting roots. Circuits were FREE in 1,024 boxes,
RETURN_Y in 256 and RETURN_XY in 256. The 33,905 starting sites included
1,454 with one active link and 6,151 with two unequal positive link weights.
The project audit counted 64,552 limited requests across these trajectories.

| Kind | First seed | Capped | SHA-256 over all raw roots in seed then tick order |
|---|---|---:|---|
| uneven | 0x57435f2026122500 | 7,105 | 72e4b716e893d2bde173973c235e4fe43aa6be99e0a5836ee46c37bc00c14380 |
| scarce | 0x57435f20261225c0 | 19,020 | 3ff4e19354e1ceafcbadd4c32123b78aa84bd57a8a405e6ed72a09e03bb92f19 |
| sparse | 0x57435f2026122680 | 3,921 | 93543ff96b09bc436a21b2e832a6f38253c72826bee83671837a12accaf23492 |
| ties | 0x57435f2026122740 | 0 | ba545d1289e9a4ca1565153380b05fe7dbe35dcacf344a3022f1974d95fbadd6 |
| short_y | 0x57435f2026122800 | 9,120 | 16ee6e666439fc7b2aa854455db19861b9fd0089c49fa2ccd55fe6d2b5b1872f |
| short_xy | 0x57435f20261228c0 | 0 | 63ad5f85a06011435eab5f62b316d40dc007809634ba283001040c500ed976f7 |
| uniform | 0x57435f2026122980 | 84 | 23e428c81e6adf1d2ed54d09594770873496f720f009defe203028e487e29eb3 |
| wide | 0x57435f2026122a40 | 25,302 | 9e850aea8e4218fdec74293c3d68a131236e2fa01dd32ccdc00c072693095fe2 |

Uneven densities exercise changing local magnetic samples. Scarce cases
force four competing demands. Sparse cases guarantee a closed link next
to a live one. Ties use half density and odd initial momenta. The y short
keeps translation symmetry along y with variable x profiles. The two-axis
short uses independent currents along rows and columns. Uniform rotations
span all circuits. Wide cases use extreme signed guides, large rational
momenta and finish at the last uint64 tick. To isolate a failure, use
_random_box(kind, seed) and run _walk for three steps. A mismatch includes
the seed or registered label, tick and differing roots or field location.

## Registered trajectories

The run includes 256 transitions per uniform row, 12 for D1 and one for
D2. I used the special dynamic field in C4 and scaled launch in U7. All
uniform rows stayed spatially uniform with no caps or circuit work and
passed their exact or bounded shadow checks. C5 returned all planes at
tick four and U7 at tick six. D1 preserved a zero residual with changing
B and nonzero deflection. D2 capped two requests and granted 2,2,1,0
in donor order while preserving the nonzero residual grid.

Each trajectory digest is SHA-256 of concatenated raw 32-byte roots from
tick zero through the last tick, without separators. A separate project-only
reconstruction parsed the registration table and built D1 and D2 directly.
Its 16 final roots and trajectory digests agreed with this test. In the
order below, each ASCII record consists of label, final root hex and
trajectory hex separated by single spaces and terminated by LF. SHA-256
of the 16 records is 206271e1932c4643992339d46d6c647d46d5ceea583d4ce7512b6a0acb5e0f59.
The test pins that digest as an additional check on the initial conditions.

| Row | Steps | Peak scale bits | Final root, both engines | Trajectory SHA-256 |
|---|---:|---:|---|---|
| C1 | 256 | 1542 | 67321a4bfdbebe8abc2dc130caf3b9a97c5eff65c02ab08c8bce67e7fb6d7507 | c369873b92bd523f7e9b31d5802968db5cf743bdcc3fe44180de771de4c503ec |
| C2 | 256 | 1047 | 892ad03d29966a6bede4ea0abdb677a0f9f1cbc971aedb45e17a3d0f84251622 | 85b840918727979becce670c4624b12883a90bd09ed9d1aac3c4f0acea630916 |
| C3 | 256 | 1047 | e194bab698694af95cc4fc6edd96c8c2f2b1c78bdbc56ffe3c4aa5f16347f6be | b072ee20af377eccb8e71b49faa29ba8c6e45a37c608ea6bfc9b2538cc99a52f |
| C4 | 256 | 595 | bd4b4b173c80efd4f84e99ffc808fc32dae44bbf49be92ee7e712c7ec1a85d4c | 5d84a80984eda4768cab9835a0ae3c8a1a1a6fa5ad1a891f0044770ddb2a4063 |
| C5 | 256 | 1 | cbe84c0499620b8e8d36f7b9cf348e225be8cd6da45371f2b281601ae941b20e | 5dbd8eddedceab56c02f3169f716414cbefe216f645ea7017834cdb61b5d6eeb |
| U1 | 256 | 1 | 8e623d11b0b5f38a39e5915b4183b6cdce795f98c33a06ee038241dedb4ceec8 | 1b1fe86f6572ea037f48b70cbeca514d0665df941a3552d44fea67eb67f15dd8 |
| U2 | 256 | 1542 | c1511690338977d42c871ff31badc0399ad95c54c3a4d8bcc798e6a5983e04c8 | 2c5d82a1ffa8ec098be53f90f2668ce2bb55d45f37b5842f3ebdbba41eb3d122 |
| U3 | 256 | 1047 | 16fe81434228cada3043a0cb31426a4f66cbf424365663192d14fc175b5aeb09 | 89dac8f198279ffc65d4b9be62f9e855688d4a5117ef60f2d209141c0b5f5ef7 |
| U4 | 256 | 1047 | 47aa5a47a0e9bd30e7528112bfa28c35e6413fbc7e820cfa0535ca94860656b9 | 44cfd7ca755288888b5c062af49377615921f33d0c13bfe52befef405d7060dd |
| U5 | 256 | 1047 | 9047cfcd240ea6db9f58aae7c7bee97ee2f034bc6aa898e2512887d337fccf64 | f0e028a94fa3c40771d0f1ecac5722cc93072cd856c1b070540c91a36aeba355 |
| U6 | 256 | 595 | 62aca679f389d163e41ddef4fe0f2d2d5fa478d22a82a70e35c9d3d54f5eb9de | 9ced22b81bb2e4ba6a2e727ecd996b8e8b1187db3b2a2b22ee5d4a0183e5c126 |
| U7 | 256 | 1 | 98ff01a029daee0967e1bd932d2eecc1cbdde76878114a79dd9935c5679d9c75 | 7a2d00c1e090349f01f0e6da23a0dad7dc01174b80cfef9dec2fad4e4d4feada |
| F1 | 256 | 1047 | 64283644b4e8c72ace2d563edf26364915d6aa7326250a13200024718fecc6ca | 9c03e0136c33eb3eb8298c61773a8fbdd6b0759b930a6b98e158cab3743825d3 |
| F2 | 256 | 595 | d57052b1a19e89102986bb2ac238c3fc4e1b47a94b0500c51d6439a18f81838c | 34f389cfd64ddcb038c61ab34befa48fd75dd9513021022f43577117bd160d5d |
| D1 | 12 | 812 | bc374239f93c88e195dda008152602e1497aa705e656d0d52661415a766dd15a | 26511fd08262b205deeb0dd87abbf9bb7ca430cc946c1f02294392b10b4fbee3 |
| D2 | 1 | 1 | a20eb29f2a53659a6557961e04c87108862e4559a559a120581b07f8af6ef6f5 | e79fa1033c9d70e99e073e2618e955ea008bbd74ec73302a0262adf824b57591 |

## Directed checks and limitations

Both §6 examples, including both published hex fixtures, passed. Equal-norm
counterfeit blocks generated with a reversed guide or a zero guide and then
given the true header failed the signed equations in both audits. The
directed suite also exercises the distance-four perturbation, 17 donor
budgets, signed half ties, unequal-density inversion of a local push,
closed links, open circuit loops, terminal ticks, representation limits,
malformed states, overflow, grid aliasing and header tampering.

The only material interface distinction for callers is that the project
allows direct guide and circuit reassignment. An audited transition rejects
either change and the root commits both values. Trust the genesis and
authenticate the predecessor. See the 18 numbered readings in
handoff/reviews/REVIEW_LatticeEM_v0.4_Ambiguities_ChatGPT_2026-12-25.md
for the reproduction and remaining API conventions. No root mismatch
required a bug attribution or a patch to the project. No frozen file was
changed and no hardware job was submitted.
