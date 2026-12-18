I cannot open or write to Google Drive from here.

# Review: QRG6 strict registration layer and WHOLE Quantum dimension score (Grok, 2026-12-17)

Repo at commit `8c7f1725efa78e6a98ee52b2f6af5b8bfe7415bf` (contains the brief and the QRG6 sources). All claims below were executed against that tree (Python 3.10 with a one-line UTC compatibility patch in `qblock_beacon.py` solely to allow import; the patch was not part of the reviewed logic). `pytest tests/test_qblock_registration6.py tests/test_qblock_registration6_mutants.py` → **47 passed**.

## 1. Line-level review of QRG6 (`src/simtheory/quantum/qblock_registration6.py`)

QRG6 is a reference validator for a trusted in-process registry, synthetic jobs only, no hardware clearance (module docstring). Registration is a frozen slots dataclass reconstructed exclusively from exact wire bytes. `RegisteredChain6` is frozen, slots, `init=False`, constructor raises `TypeError`. Opening requires raw bytes that survive `Registration.from_bytes` (magic `QRG6`, version 1, exact length 232, round-trip equality). Policy, beacon descriptor, genesis, schedule, anchor, and publication evidence are bound by hash or exact byte match against the registry’s pinned trusted set. Every admitted height is logged under the registration hash; a second differing payload for the same height is `C6-ATTEMPT`. Beacon conflict suspends the registration. Horizon, FAIL reason 0, and synthetic count matching are enforced.

**No P0 or P1 faults found in the public API or the invariants the tests and mutants exercise.**

Residual observations (none of which admit a forged registration or change a successor under the stated rules):

- `qblock_registration6.py:53-56` (`Registration.from_bytes`) and `:168` (`MemoryRegistry.open`): non-bytes, bytearray, wrong magic, wrong version, or truncated/extended wire are rejected with `C6-REG-FORMAT`. Runnable confirmation below.
- `qblock_registration6.py:217-220` and the frozen/slots design: ordinary attribute assignment and `dataclasses.replace` on a live `RegisteredChain6` or its `Registration` raise. `object.__setattr__` can still mutate fields (inherent to Python frozen dataclasses). After such a mutation the recomputed `hash()` no longer matches the registry’s recorded identity, so the next `_next`/`active` call fails with `C6-REG-DUPLICATE`. Private construction via `object.__new__` does not yield a usable mutable stand-in that the registry will accept for further appends. This is an in-process bypass of the frozen protection, not a public typed-interface acceptance of a stand-in.
- Dummy `Chain5.start(..., 0, 1)` at `:174` before the real start has no observable side effects on the paths tested (early rejects leave the lookup call list empty).
- Open items already stated in `runs/2026-12-17_qblock_registration6_beacon_attack.md` and the ChatGPT reviews remain open: real (non-synthetic) publication proof, durable registry, provider-signed accounting of hardware attempts, full independent verifier (P1-C5R-10), full steering statistics (P1-C5R-11). These are outside the synthetic trusted-registry scope of the current module.

No other findings with a runnable counterexample that produces an incorrect accept or an incorrect reject under the contract’s stated rules.

## 2. ChatGPT P0-C5T-01 (mutable stand-in accepted as a registration)

The original finding (against the pre-QRG6 code) was that a `SimpleNamespace` (or equivalent) exposing the expected attributes and methods was accepted and could then have its horizon mutated after the first admission.

Against QRG6 the equivalent attack is refused at the wire boundary.

Executed counterexample (abbreviated; full script reproduced the fixture used by the tests):

```text
Valid open succeeded, horizon: 2
NS raw rejected: Reject C6-REG-FORMAT
bytearray wire rejected: Reject C6-REG-FORMAT
...
All direct mutable stand-in attempts blocked by byte-only open path.
```

`Registration.from_bytes` and `MemoryRegistry.open` require `type(raw) is bytes` and exact round-trip equality. A namespace, a bytearray, or any other stand-in never becomes a `Registration` that the registry will open. Post-construction `object.__setattr__` on the resulting frozen object changes the hash and is then rejected by the registry’s identity check. **P0-C5T-01 does not work against QRG6.**

## 3. WHOLE Quantum dimension score

Scored on the observable state of the repository at this commit (hardware runs, chain designs, registration layers, beacon checker, tests, golden files, white-paper statements). Prior contributions by this reviewer are excluded from the assessment.

| Sub-score | Score | Rationale |
|-----------|-------|-----------|
| Hardware evidence | 4/10 | Pre-registered quantum-walk and phase-sensitive tests have real IBM Fez (pass) and Kingston (pass on walk, fail on phase-sensitive under the registered rule) runs with raw counts, calibration, and reproducible verification commands. The quantum-block contract itself has never advanced a region from a physical measurement (explicitly noted in the white paper and run notes). Schwinger model is frozen but unexecuted on hardware. |
| Ledger integration | 5/10 | Five successive chain designs exist; Chain 5 + QRG6 bind a beacon schedule, registration hash, policy, and synthetic verification into the ledger-style append path. Measurement no longer selects the successor (by design). Integration remains synthetic-only; no end-to-end hardware measurement has been admitted under a registered quantum block. |
| Adversarial integrity | 7/10 | Multiple broken designs were measured and closed. QRG6 plus its 31-mutant suite, beacon adversarial tests (forged padding, modulus, serialisation, gaps, forks, etc.), and prior review rounds give strong coverage of the software rules that are implemented. Residual open items (real publication, durable registry, full independent verifier, complete steering statistics) keep the score from being higher. |
| Reproducibility | 6/10 | Extensive pytest suites, golden files, a committed fixture of 20 real NIST Beacon 2.0 pulses, documented run notes, and a historical NIST replay under QRG6. Independent Go checker work has had repeated round-trip and coverage issues and is not yet a complete production verifier of the registered path. |

**Overall: 5.5 / 10.**

The single change that would raise the score most is a prospective (pre-publication) registration of a small quantum-block experiment that is then executed on real quantum hardware, with the resulting histogram admitted (or correctly refused) under QRG6 rules and independently re-checked from the published records. That would simultaneously move hardware evidence, ledger integration, and the residual open adversarial/reproducibility items.
