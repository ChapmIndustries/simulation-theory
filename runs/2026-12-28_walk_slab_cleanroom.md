# KD | Independent WalkSlab v0.1 comparison | 2026-12-28

**Registration SHA-256** `86bbbed6273b27035cb739711dd4e221c2b01eea462db6ff5c9e96ee15d07bee`

**PASS.** Both implementations agreed exactly on all 391 registered
trajectories. There is no first differing case, tick or component.
Four separate constructor probes disagreed. The update and accounting
rules were reproducible on the shared domain. The contract needs a more
precise definition of which initial settings are admissible.

## What was frozen

- Brief revision dea7bcf36c66acb94cf5f7c7feb15e74907b630e specifies base
  f8d30727eb78858c7890cf6c59139f738e202e5b. The verified HTTPS ZIP at that
  base supplied the files after Git's certificate check failed.
- I read AGENTS.md first and checked the project spec and changelog.
  At the reference freeze the extracted tree held only AGENTS.md, the
  [contract](../docs/contracts/CONTRACT_WalkSlab_v0.1.md) and the new
  [reference](../impl/walk_slab_ref.py). The contract was the only
  physics source. The original law, experiment, tests and registration
  were still inside the archive.
- Reference SHA-256 `f8d1dd9c1390973faf0812f66f02b595f373f7c8c631c02d58dfd591dc780004`
  at 05:13:02 UTC. I subsequently read the original plan and interfaces
  to fix the shared domain and bind component names. I froze the
  [KD registration](2026-12-28_walk_slab_cleanroom_REGISTRATION.md) at
  05:13:50 UTC before drawing the population, running tests or evolving
  either implementation. Both files stayed byte-identical. These are
  local time readings and hashes without a third-party timestamp.
- The [driver](../experiments/walk_slab_cleanroom.py) verifies both plans,
  the law, experiment, contract and reference at entry. Its adapter only
  maps settings, component names and output formats. Each implementation
  initializes its own state and always advances its own prior state.
  Worker results are read in registered order.

## Coverage and observations

| Population | Cases | Transitions | States incl. genesis | Column checks | Holds | Resumptions |
|---|---:|---:|---:|---:|---:|---:|
| XB-10 | 19 | 11,520 | 11,539 | 15,231,480 | 899 | 2 |
| Seeded | 372 | 35,283 | 35,655 | 1,023,171 | 13,232 | 825 |
| Total | 391 | 46,803 | 47,194 | 16,254,651 | 14,131 | 827 |

There were 32,672 funded moves. A resumption counts a funded move immediately
after a refusal. The 16 main trajectories never stalled. X16 stayed dark for
640 ticks. Of 320 proposals at K=224, the vacuum case X17 refused 170 and
the seven-site slab X18 refused 89. Both resumed once. This exercises the
field feedback on payment decisions even when the port has stopped.

The random seed was `0x4B44584210`. All 31 even periods appeared 12 times
each. The four groups of 93 were vacuum, left-only track overlap,
right-only overlap and a slab clear of the track. Widths spanned 5 to
48, durations 10 to 201 and initial fuel 0 to 59,255. There were 32
zero-fuel cases, 36 one-unit cases and 49 tracks touching a row boundary.
An independent enumeration reproduced every tuple and duration. All 391
settings were distinct. This is a stratified finite test, with no estimated
error rate for arbitrary inputs.

At every state, KD compared tick, phase, representative x and y, K numerator,
D, every integer of X, Y, B and p, all four accounts, their sum and H at each
column. Thus 65,018,604 plane entries and 188,776 individual account values
were compared. The active-site mask is fixed by the shared settings.
The reference uses a literal port word to propose hops and derives the
audit direction from consecutive coordinates. Only local or adjacent fields
enter the step. Sums and hashes enter verification only.

The comparison uses numerators over 4 D² for doubled energies. Onboard
energy contributes 4 D k. The field account combines 4 Σ(X²+Y²+4B²−B ΔY)
using numerator planes and forward ΔY. Bare kinetic and stagger contribute
Σp² and −ΣpY separately because p vanishes outside the slab. The site sum
plus onboard and the four-account sum on each side had to equal 4 D² K₀.
The two transition audits check both the field-work balance and local
closure with transported K. A westward hop transports old K and an eastward
hop transports new K. No carried-forward correction or numerical tolerance
was used. No exception, incomplete case or differing integer occurred.

Each terminal state was also encoded and hashed independently. All 19
full XB-10 digests agreed with a separate run of the upstream experiment.
The [original note](2026-12-27_walk_slab.md) publishes only 12 hexadecimal
digits per case. All 19 prefixes matched by label. The upstream spectral
and control checks passed. Floating-point spectral analysis is separate
from the integer KD decision.

## Contract errata proposed for input validation

The four probes were explicitly outside the trajectory verdict before the
run. Their first difference occurs at construction, before tick 0. Records
below are (P,L,K,W,o,a). The quoted phrases refer to the base contract.
The proposed wording follows Setup in the pinned repository. It leaves
the update stencil unchanged.

| Probe | Settings | Frozen reference | Repository | Missing rule and proposed text |
|---|---|---|---|---|
| D1 | (8,0,1,4,1,2) | accepts | rejects, domain | Line 36, “Use W periodic columns” gives no minimum. Require integer W ≥ 5. |
| D2 | (8,0,1,5,4,0) | accepts | rejects, track outside row | Lines 53–54 place the walker at o or o+1. Require 0 ≤ o ≤ W−2. The two track columns must be consecutive without wrapping. |
| D3 | (8,2,1,5,1,4) | accepts | rejects, slab outside row | Line 42, “L consecutive sites beginning at a” permits a cyclic reading. For L > 0 require 0 ≤ a and a+L ≤ W. The slab occupies [a,a+L) without wrapping. |
| D4 | (8,0,1,5,1,5) | rejects, noncanonical column | accepts | Line 42 leaves the empty case implicit. L=0 denotes vacuum and permits 0 ≤ a ≤ W, including the one-past-end value. Preserve a in the settings record. |

Suggested combined replacement for the geometry clauses:

> All six settings are integers. W ≥ 5, 0 ≤ o ≤ W−2, 0 ≤ L ≤ W and
> 0 ≤ a ≤ W−L. The track uses columns o and o+1. The slab contains
> precisely those columns i with a ≤ i < a+L. The track must have at least
> one vacuum endpoint. Neither interval wraps. Neighbour reads in the field
> stencil are periodic modulo W. An empty slab permits a=W.

The original period and fuel restrictions continue to apply. For a portable
checksum definition, lines 127–131 could also specify SHA-256 over six ASCII
lines (settings, header, X, Y, B, p), one space between canonical decimal
integers, no leading or trailing spaces and a final LF on every line.
The two encoders agreed without this clarification. No change to a
physics equation is supported by this run. Keep the frozen reference
unchanged as evidence of how the existing text was interpreted.

## Replay and evidence

Use CPython 3.12.16, pytest 9.2.0 and the named base. Install the five
delivered files at their paths. Run these commands at repository root.

    PYTHONPATH=src:. python3 -m experiments.walk_slab_cleanroom
    python3 -m pytest -q tests/test_walk_slab.py tests/test_walk_slab_cleanroom.py
    PYTHONPATH=src:. python3 -m experiments.walk_slab

The [new tests](../tests/test_walk_slab_cleanroom.py) and original suite
passed 40/40 (17 new, 23 existing, including 12 injected faults). The
tests exercise the worked examples, exact-zero funding, rejection with
continuing field motion, locality, westward transport, and maximum period.
Moving a pulse without changing the aggregate accounts exposed both changed
sites. Opposite kinetic and stagger errors were detected despite an unchanged
total. A deliberate digest error was also detected. An external pytest
plugin emitted a deprecation warning on the first invocation. With plugin
autoload disabled all 40 passed again. Seven related offline test files
passed 135/135 after extracting one omitted XB-9 plan from the same archive.
The initial missing-file failure is retained in the handoff. This coverage
does not extend to the entire repository or any hardware.

Receipts use LF-terminated, single-space ASCII records in case order.

- Manifest (id P L K W o a T) SHA-256
  `411cec3c90d09a286dcfa2574022e3b7b1c62b3793934407deabe8471cfa1e1f`.
- Each account history hashes tick, onboard, field, kinetic and stagger
  numerators from genesis through T. The summary hashes id, state count,
  holds, resumptions, terminal digest and account-history digest per case.
- XB-10 summary `4124422309dc17e525fb87f68a52240c47f36eca696e6a5988695418eb6d8fc8`.
- Seeded summary `b159d7ac34a614fa2cbec1ce76dfeeb36b06e94fdf314d3ea2db0c43a632f39c`.
- Combined summary `c07ad795e8b03676b7fa1238f03a2ec922f55925dbf1e9049451edc6884147c9`.
