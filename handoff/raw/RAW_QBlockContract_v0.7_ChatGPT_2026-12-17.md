Google Drive was not used, as requested. The complete delivery is below.

# Part 1 — Third adversarial review

**Reviewed commit:** `8eb93f4abc0af35e049b00bfa21d96cc57fc1406`  
**Repository:** [ChapmIndustries/simulation-theory](https://github.com/ChapmIndustries/simulation-theory/tree/8eb93f4abc0af35e049b00bfa21d96cc57fc1406)  
**Disposition:** Core substantially improved. Registered admission remains incomplete. **Registration A remains NOT FROZEN.**

I used the commit specified inside the brief, incorporating your clarification that PR 74 subsequently merged unchanged.

I retrieved the implementation, tests, inherited model, previous review, v0.6 contract, beacon specification, golden artifacts and experiment sources through GitHub. I executed the Python tests and steering experiment against the pinned source with the actual ledger hash and Schwinger implementation.

## 1.1 Eleven previous findings

Line references below refer to the following files.

- C — `src/simtheory/quantum/qblock_chain5.py`
- R — `src/simtheory/quantum/qblock_registration.py`
- T — `tests/test_qblock_chain5_review.py`
- U — `tests/test_qblock_registration.py`
- G — `tests/test_qblock_chain5_golden.py`
- V — `tests/test_qblock_chain5_conformance.py`
- S — `experiments/qblock_steer_v6.py`
- Go — `impl/go/qblock5/main.go`

| Finding | Status | Evidence and remaining obligation |
|---|---|---|
| P0-C5R-01 | **Partly** | R176–205 binds the legacy registration hash and freezes the wrapper. R37–41 still implements 200-byte QRG5. R187–199 accepts an unchecked registration object and arbitrary callback. No QRG6 policy commitment or authenticated qualification. |
| P0-C5R-02 | **Closed** | C65–87 constructs a new immutable Manifest from strictly typed entries. C278–285 validates the resulting commitments. T322–334 exercises mutation of the original list. |
| P1-C5R-03 | **Closed for the reported defects** | C390–396 checks all three sidecar members before parsing embedded evidence. R231–249 checks byte framing and height before horizon. The legacy horizon identifier remains subject to migration. |
| P1-C5R-04 | **Partly** | C337–344 checks record width before lookup. C340 and T385–397 retain `C5-RECORD` for malformed builder ingress, contrary to the proposed correction. R216–229 still lets horizon pre-empt invalid builder arguments. |
| P1-C5R-05 | **Closed** | R156–157 checks the entire horizon before lookup. U445–450 covers a representable first pulse and overflowing last pulse. |
| P1-C5R-06 | **Partly** | R73–93 and R110–126 fix strict registration fields and zero identity. R146 lacks exact external publication-index type checking. R194–197 still performs anchor checks ahead of genesis validation. R274–284 remains an optional local book. |
| P1-C5R-07 | **Partly** | C65–87 and C317–331 repair core validation and narrow missingness. R169–173 still accepts mutable anchor values and leaks an exception for malformed results. R195 can leak malformed genesis exceptions. |
| P0-C5R-08 | **Open** | R135–173 still relies on a supplied publication scalar. The authenticated beacon module materially improves offline evidence verification, but registered opening has no mandatory publication proof or persistent conflict suspension. |
| P0-C5R-09 | **Open** | C449–464 permits arbitrary core reasons, as intended. R224–229 forwards them without registered policy enforcement. No audited first-attempt or preselection evidence gate. |
| P1-C5R-10 | **Partly** | Go525–535 removes the expected-answer fallback. G45–49 still obtains Genesis and Manifest from the demonstration implementation. V312–333 substitutes FAIL for two REVEAL-related tests. Complete independent coverage remains outstanding. |
| P1-C5R-11 | **Partly** | S117,131,159,179,220,232–235 show genuine submissions and paired reporting alongside incomplete branch comparisons, an ineffective withholding comparison and an unexecuted selective-verification diagnostic. |

**Total: 3 closed, 6 partly closed, 2 open.**

The four previous P0 findings now stand at one closed, one partly closed and two open.

## 1.2 New findings with executed counterexamples

### P0-C5T-01 — The frozen registration wrapper accepts a mutable substitute

R187–199 accepts an object implementing the expected attributes and methods without requiring a validated immutable Registration.

I passed a `SimpleNamespace` holding the fields and bound hashing methods of a genuine one-height registration. After its first admitted FAIL, the horizon correctly rejected another height. Changing the namespace's horizon to two then admitted height two.

Executed output:

```text
proxy 1 QRG5-HORIZON 2
```

The original registration hash stayed bound to the one-height registration.

This is an in-process typed-interface fault. It requires access to the Python construction interface. It does not demonstrate a forged wire registration or cryptographic collision.

**Remedy:** Decode exact registration bytes into a privately retained, validated immutable snapshot. Do not accept a caller-supplied object merely because it exposes the expected methods. Reconstruct all qualified state from that snapshot.

### P1-C5T-02 — Registered builders reverse error precedence

R216–229 checks horizon before inspecting supplied builder arguments.

Executed with a one-height registration:

```text
builder C5-RECORD QRG5-HORIZON QRG5-HORIZON
bytes C5-FORMAT C5-HEIGHT QRG5-HORIZON
```

The byte path now handles the three cases correctly under its legacy identifier. The builder still masks an empty embedded record and a Boolean FAIL reason after the horizon.

The required builder results under v0.7 are `C5-FORMAT` and `C5-REASON`, respectively.

### P1-C5T-03 — Withholding can accept a forbidden submission without failing the experiment

S131 returns the honest basis directly. S220 checks `outcomes[1:]`, exempting the first submission even in the withholding condition, where every submission is supposed to be invalid.

I introduced a controlled test substitution that accepts the first wrong-index FAIL. The actual experiment driver completed successfully.

```text
mutant {'alternatives_admitted': 1, 'alternatives_built': 15, 'paired_disagreements': 0, 'reject_identifier_counts': {'C5-HEIGHT': 14}, 'trials': 1}
```

The experiment reported zero disagreements despite the deliberately introduced invalid acceptance.

This establishes a defect in the experiment's detection logic. It does not establish that the pinned unmodified chain accepts a wrong index.

**Remedy:** Require zero admitted withholding substitutions, including candidate zero. Report the actual attacked history as incomplete where appropriate. Never substitute the honest answer for the attacker's resulting state.

### P1-C5T-04 — Candidate counts substantially overstate the tested branch space

An executed trial produced:

```text
presign_16 9 {'accepted': 1, 'C5-HEIGHT': 15}
withhold_16 9 {'C5-SELECT-INDEX': 15}
abort_retry_10 9 {'accepted': 1, 'C5-HEIGHT': 9}
histogram_shaping_8 9 {'accepted': 1, 'C5-HEIGHT': 7}
grind_previous_64 10 {'accepted': 2}
```

S117 and S159 advance the shared chain rather than creating independent branches. S179 terminates previous-block grinding after the first accepted candidate.

Consequently, the experiment does not exercise sixteen admissible presigned branches, eight admissible shaped histograms or sixty-four admissible previous histories.

S232–235 sets `verified = 0` and executes an empty loop. The returned `undefined` is predetermined.

**Remedy:** Preserve an immutable common parent for each branch. Admit each candidate against that parent, advance each successful branch independently, retain the resulting trajectories, and compute selective-verification statistics from actual admitted histories.

### Remaining previously identified faults independently reproduced

| Input | Actual result | Required disposition |
|---|---|---|
| Publication scalar `True` | Accepted | Reject invalid type |
| Publication scalar `0.5` | Accepted | Reject invalid type |
| Publication scalar `"0"` | `TypeError` | Controlled rejection |
| Mutable 64-byte anchor | Accepted | Reject |
| Anchor callback returns `None` | `TypeError` | Controlled rejection |
| Malformed genesis at registered opening | `ValueError` | `C5-GENESIS` |
| Wrong genesis and wrong anchor | `QRG5-ANCHOR` | Genesis rejection first |
| Registered FAIL reason 7 | Accepted | `C5-REASON` under Registration A |

These are confirmations of unresolved portions of the earlier findings. I have not counted them again as new findings.

## 1.3 Corrected Go checker

The previous expected-answer fallback is removed.

The Go implementation now distinguishes decisions it can independently make from decisions it cannot make. This is an important reproducibility improvement.

Its remaining limitations are visible in the source.

| Capability | Assessment |
|---|---|
| Independent BLAKE2b implementation | Present |
| Exact reference weights | Present and agree with executed Python reference |
| Forced successor | Present |
| Envelope rejection checks | Partial |
| Full Genesis and Manifest semantic decoding | Missing |
| Embedded record decoding | Missing beyond limited framing |
| Numerical acceptance | Missing |
| Receipt accounting | Missing |
| Sidecar digest verification | Missing |
| Registered admission | Missing |
| Complete admitted-state reconstruction | Missing |

Go310–394 also hardcodes the rejection fixture's schedule of 1000 and 1. The accepted-block loop hashes records and computes expected scheduled bases without running complete admission on those records.

The run note reports **112 checks and nine uncovered rejection cases**. I confirmed the corrected reporting logic by inspection. I could not independently execute Go in this environment.

The nine uncovered rejection cases are embedded height, embedded parent, receipt reuse, numerical acceptance, verdict, REVEAL successor, successor root, calibration contents and stored shot count.

The Go checker should receive credit as a partial independent implementation.

## 1.4 Exactly what steering v6 establishes

I independently reran the experiment. Its persisted JSON matched the pinned result byte for byte.

| Experiment | Built | Admitted | Principal rejection | Paired disagreements |
|---|---:|---:|---|---:|
| Presign 16 | 8,000 | 500 | 7,500 HEIGHT | 0 |
| Withhold 16 | 7,500 | 0 | 7,500 SELECT-INDEX | 0 |
| Abort/retry 10 | 5,000 | 500 | 4,500 HEIGHT | 0 |
| Histogram shaping 8 | 4,000 | 500 | 3,500 HEIGHT | 0 |
| Grind previous 64 | 1,000 | 1,000 | None | 0 |

The output supports the following claims.

1. The implementation rejected the submitted wrong-index candidates in the unmodified run.
2. After a height was admitted, the tested repeated closures of that height were rejected.
3. The first admitted presign and histogram candidates reached the same basis as their corresponding honest comparison.
4. The two-block grinding path produced the honest final basis on its one accepted branch per trial.
5. The particular experiment is deterministically reproducible.

It does **not** establish successful completion of the registered steering protocol. In particular, the target argument is unused by the attack functions, withholding comparisons are vacuous, and previous-block grinding never compares sixty-four admitted preceding records.

The mathematical conditional non-steering argument remains considerably stronger than this experimental evidence. Once the initial basis, schedule, canonical pulse sequence and selection function are fixed, induction establishes equality of physical states at every common admitted height.

That argument does not establish schedule fairness, evidence completeness, hardware authenticity or resistance to suppression of entire experiments.

## 1.5 Revised WHOLE Quantum score

| Dimension | Previous | Revised | Reason |
|---|---:|---:|---|
| Hardware evidence | 4.0 | **4.0** | No new qualifying registered hardware chain |
| Ledger integration | 6.0 | **6.5** | Immutable manifest, improved ordering and stronger schedule handling |
| Adversarial integrity | 5.0 | **5.5** | Genuine core repairs and authenticated pulse verification, with registration and experiment faults remaining |
| Reproducibility | 7.0 | **7.5** | Historical signed fixture, corrected Go reporting and reproducible Python experiments |
| **WHOLE Quantum** | **5.5** | **5.9** | Equal-weight mean of 5.875, rounded to one decimal |

This score is a review judgment. I have not awarded implementation credit for the proposed contract below.

## 1.6 Execution record

The following relevant commands were run in a scratch tree populated from the pinned GitHub source. The nine staged test modules were the chain-5 core, conformance, golden, review and mutation suites, the two registration suites and the two beacon suites.

### Initial targeted tests

```text
$ PYTHONPATH=src pytest -q tests/test_qblock_chain5_review.py tests/test_qblock_registration.py | tail -18
........................................................................ [ 60%]
................................................                         [100%]
=============================== warnings summary ===============================
../../../opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14
  /opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
120 passed, 1 warning in 0.41s
```

### Expanded test execution

After staging the beacon and golden artifacts:

```text
$ PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src pytest -q tests | tail -8
........................................................................ [ 31%]
........................................................................ [ 62%]
........................................................................ [ 93%]
................                                                         [100%]
232 passed in 3.40s
```

After adding the conformance and mutation modules:

```text
$ PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=src pytest -q tests | tail -10
........................................................................ [ 19%]
........................................................................ [ 38%]
........................................................................ [ 58%]
........................................................................ [ 77%]
........................................................................ [ 97%]
..........                                                               [100%]
370 passed in 4.71s
```

These are 370 collected test cases in the staged modules. They are not 370 distinct substantive conformance properties.

### Model and weight extraction

```text
$ PYTHONPATH=src python - <<'PY'
from simtheory.quantum import qblock as q
print(q.model_bytes().hex())
for b in q.NEUTRAL:print(b,q.state_bytes(b).hex(),q.sw.particles(b,4),q.sw.field_energy(b,4),*q.reference_weights(b).values())
PY
51424d4f44454c310400000028000000090000002900000002000000010000000200000002000000
3 0302010200 2 1 534309 404554 27481 27481 5042 1133
5 0502020200 0 0 165095 163543 221677 221677 164133 63875
6 0603020200 2 1 112538 136620 279849 221834 127865 121294
9 0902020300 2 1 112538 136620 221834 279849 127865 121294
10 0a03020300 4 2 74386 153622 221677 221677 80782 247856
12 0c03030300 2 3 1133 5042 27481 27481 494313 444550
```

### Steering execution and comparison

```text
$ python experiments/qblock_steer_v6.py | head -5
presign_16: built 8000 admitted 500 disagreements 0
withhold_16: built 7500 admitted 0 disagreements 0
abort_retry_10: built 5000 admitted 500 disagreements 0
histogram_shaping_8: built 4000 admitted 500 disagreements 0
grind_previous_64: built 1000 admitted 1000 disagreements 0

$ cmp pinned.json runs/2026-12-16_qblock_steer_v6.json && echo IDENTICAL
IDENTICAL
```

Here `pinned.json` was the GitHub connector's copy of the committed steering result.

### Complete executed adversarial probe

```bash
PYTHONPATH=src:experiments python - <<'PY'
from dataclasses import replace
from types import SimpleNamespace
import qblock_steer_v6 as s
from simtheory.quantum import qblock_registration as r
g,m=s.demo.setup()
p=lambda i:bytes(64)
a=r.Registration(b'x'*32,bytes(32),g.hash(),1,1,1,0,p(0))
def op(x=a,y=g,z=p,t=0):return r.open_registered_chain(x,y,m,z,t)
def check(f):
 try: f(); return 'OK'
 except Exception as e:return getattr(e,'code',type(e).__name__)
print('time',*[check(lambda:op(t=t)) for t in (True,0.5,'0')])
print('anchor',*[check(lambda:op(z=lambda i:v)) for v in (bytearray(64),None)])
print('genesis',check(lambda:op(y=replace(g,seed=b'x'))))
print('order',check(lambda:op(replace(a,genesis_hash=bytes(32),anchor_pulse_value=b'x'*64))))
c=op(); d=c.append_fail(7)
print('builder',check(lambda:c.append_reveal(b'',None)),check(lambda:d.append_reveal(b'',None)),check(lambda:d.append_fail(True)))
print('bytes',*[check(lambda:d.append(v)) for v in (b'',s.c5.FailRec(d.chain_tip,1,3,p(3),0,5).to_bytes(),s.c5.FailRec(d.chain_tip,2,3,p(3),0,5).to_bytes())])
x=SimpleNamespace(**vars(a),first_selecting_pulse=a.first_selecting_pulse,hash=a.hash)
e=op(x).append_fail()
print('proxy',e.quantum_height,check(e.append_fail),end=' ')
x.horizon=2
print(e.append_fail().quantum_height)
for name,f in s.ATTACKS:
 o=[]; b=f(0,6,o); print(name,b,dict(s.Counter(o)))
s.TRIALS=1
s.ATTACKS=[('withhold_16',s.withhold_attack)]
import contextlib,io,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
 s.OUT=Path(tmp)/'mutant.json'
 old=s.c5.Chain5.append
 s.c5.Chain5.append=lambda self,data,side=None: self.append_fail() if s.c5.FailRec.from_bytes(data).select_index==1000 else old(self,data,side)
 with contextlib.redirect_stdout(io.StringIO()):s.main()
 print('mutant',s.json.loads(s.OUT.read_text())['attacks']['withhold_16'])
PY
```

Actual output:

```text
time OK OK TypeError
anchor OK TypeError
genesis ValueError
order QRG5-ANCHOR
builder C5-RECORD QRG5-HORIZON QRG5-HORIZON
bytes C5-FORMAT C5-HEIGHT QRG5-HORIZON
proxy 1 QRG5-HORIZON 2
presign_16 9 {'accepted': 1, 'C5-HEIGHT': 15}
withhold_16 9 {'C5-SELECT-INDEX': 15}
abort_retry_10 9 {'accepted': 1, 'C5-HEIGHT': 9}
histogram_shaping_8 9 {'accepted': 1, 'C5-HEIGHT': 7}
grind_previous_64 10 {'accepted': 2}
mutant {'alternatives_admitted': 1, 'alternatives_built': 15, 'paired_disagreements': 0, 'reject_identifier_counts': {'C5-HEIGHT': 14}, 'trials': 1}
```

### Execution limitations

```text
$ go version
Go: Unknown option: version

$ go help
Go: Unknown option: help
```

| Command or activity | Status |
|---|---|
| `go vet ./...` | NOT RUN |
| `go test -count=1 ./...` | NOT RUN |
| `go run . verify ../../../experiments/golden/qblock_chain5_golden.json` | NOT RUN |
| Full repository pytest outside the nine staged modules | NOT RUN |
| Repository lint and strict type checking | NOT RUN |
| Real-time beacon retrieval | NOT RUN |
| Quantum hardware execution | NOT RUN |
| QRG6 production admission | NOT RUN |
| Prospective hardware registration | NOT RUN |

---

# Part 2 — Complete replacement contract

FILE: docs/contracts/CONTRACT_QuantumBlock_v0.7.md

~~~~markdown
# CONTRACT_QuantumBlock v0.7

Date: 2026-12-17
Status: PROPOSED
Hardware profile: Registration A, NOT FROZEN
Supersedes: CONTRACT_QuantumBlock v0.6
Reference implementation reviewed: 8eb93f4abc0af35e049b00bfa21d96cc57fc1406
Architecture: Design B, scheduled beacon selection

## 1. Scope

1.1. This document specifies the chain-5 quantum-region state
machine, original-byte evidence commitments, strict registration,
the BND1 authenticated beacon profile, registered experiment
requirements and conformance obligations.

1.2. Rules containing MUST, SHALL or REQUIRE are mandatory.
MAY identifies an explicitly permitted choice.

1.3. The numbered rules, referenced tables and formulas in this
document completely specify core verification. An implementation
may use the golden JSON as test input without importing the
reference implementation or regenerating its demonstration data.

1.4. Registered verification additionally requires the independently
approved external trust, publication, provider and audit evidence
specified here. The historical unregistered golden JSON does not
supply these external facts.

1.5. A quantum region has one classical boundary state. The
approved physical model is the four-site, two-tick Schwinger
model specified below.

1.6. At each admitted height the scheduled beacon value selects
a successor using the approved reference distribution.

1.7. REVEAL supplies passing measurement evidence. FAIL advances
the same physical process without passing measurement evidence.

1.8. Neither a measurement histogram nor any producer-controlled
evidence field participates in physical successor selection.

1.9. Without an authenticated scheduled pulse, neither record kind
can advance.

1.10. The contract does not establish quantum advantage, trustless
measurement provenance, Byzantine consensus, absolute beacon
unpredictability, or the simulation hypothesis.

1.11. Historical chain-3, chain-4, QRG5 and histogram-selected
experiments retain their original historical meanings. Their
records cannot substitute for the formats defined here.

1.12. Implementation status is separate from specification status.
A requirement remains mandatory when the reviewed implementation
does not yet implement it.

## 2. Common encoding and hashing

### 2.1. Integers and bytes

2.1.1. Unless explicitly designated big-endian, every unsigned
integer is encoded little-endian, without padding.

2.1.2. U8, U16, U32 and U64 occupy one, two, four and eight bytes.
Their inclusive ranges are zero through 2^width minus one.

2.1.3. Define MAX64 = 18446744073709551615 and
MAX32 = 4294967295.

2.1.4. LE32(x) and LE64(x) mean the exact corresponding
little-endian unsigned encodings. BE32 and BE64 denote big-endian.

2.1.5. All offsets are zero-based. A field occupies its specified
length beginning at its offset. Concatenation is denoted by ||.

2.1.6. Typed integer fields MUST contain genuine integers within
their declared widths. Booleans, floats and coercible strings
are invalid. Python implementations require type(x) is int.

2.1.7. Binary fields MUST be immutable byte strings of their
specified lengths. Python implementations require type(x) is bytes,
including artifact fields whose length is variable.

2.1.8. No packing operation may silently wrap, truncate, pad,
coerce or normalize invalid input. The explicit identifier
padding rule is the sole identifier-padding operation.

2.1.9. Temporary construction objects may exist before validation.
They MUST NOT be admitted, serialized as valid records or exposed
as validated state before their checks succeed.

2.1.10. Every decoded canonical binary artifact MUST re-encode
to its exact original bytes. Reject trailing data.

2.1.11. Compute intermediate sums and products with sufficiently
wide exact integers. Check representability before conversion
to a narrower type.

2.1.12. JSON transport MUST reject duplicate keys, non-finite
numbers and fractional representations of integer fields.
Parse U64 values without converting through binary floating point.

2.1.13. Hexadecimal transport represents consecutive complete
byte pairs without prefixes, whitespace or separators. Accept
uppercase and lowercase digits. Emit lowercase for canonical
project-generated golden files.

2.1.14. Genesis, Manifest, Registration, approved descriptors,
policy, schedule and admitted configuration MUST be deeply
immutable or privately validated immutable snapshots.

2.1.15. Caller-owned mutable containers MUST NOT remain reachable
as changeable admitted configuration. A frozen wrapper around
mutable caller-supplied fields is insufficient.

2.1.16. Interfaces accepting typed configuration MUST validate
the concrete supported type and all fields, or serialize and
independently decode canonical bytes. Structural similarity,
caller-supplied methods and duck typing do not establish validity.

### 2.2. Hash domains

2.2.1. Define H(P,X) as unkeyed BLAKE2b with digest length
32 bytes, input X, zero salt, sequential mode, fanout 1,
depth 1, and personalization P.

2.2.2. Personalization is the exact ASCII byte string in the
following table, right-padded with zero bytes to 16 bytes.
The string MUST NOT exceed 16 bytes.

2.2.3. Digest length is a BLAKE2b initialization parameter.
Do not truncate a separately computed 64-byte BLAKE2b digest.

| Symbol | Exact ASCII personalization |
|---|---|
| P_GENESIS | st-qb-genesis |
| P_STATE | st-qb-state |
| P_BLOCK | st-qb-block |
| P_SELECT | st-qb-select |
| P_LOGICAL | st-qb-logical |
| P_EXECUTED | st-qb-executed |
| P_CALIB | st-qb-calib |
| P_MODEL | st-qb-model |
| P_MANIFEST | st-qb-manifest |
| P_START5 | st-qb-c5-start |
| P_SELECT5 | st-qb-c5-select |
| P_REVEAL5 | st-qb-c5-reveal |
| P_FAIL5 | st-qb-c5-fail |
| P_REG6 | st-qb-c6-reg |
| P_BEACON6 | st-qb-c6-beacon |
| P_POLICY6 | st-qb-c6-policy |
| P_ATTEMPT6 | st-qb-c6-attempt |

2.2.4. The inherited P_SELECT domain is documented for historical
compatibility. It MUST NOT determine a chain-5 successor.

2.2.5. The legacy QRG5 domain st-qb-c5-reg applies exclusively
to the earlier 200-byte registration format.

2.2.6. Fixture-only domains include st-qb-synth for synthetic
counts, conf-fixture for the 100/5 test schedule and fake-nist
for steering v6. These are not production beacon domains.

2.2.7. Hash the original admitted canonical bytes of each artifact
under its designated domain. Never hash an alternative repaired
representation.

### 2.3. Common rejection semantics

2.3.1. A public rejection carries one stable identifier.

2.3.2. The first failed rule in the applicable ordered sequence
determines that identifier.

2.3.3. Diagnostic text is optional. Implementations MUST NOT
depend on parsing another implementation's exception text.

2.3.4. Unexpected operational failures MUST NOT be reported as
successful validation or as a different expected rejection.

2.3.5. Predictable malformed-input exceptions MUST be translated
to the specified rejection identifiers.

2.3.6. Rejection preserves the entire preceding admitted state.
Operational suspension and retention of conflict evidence are
separate from the admitted ledger state.

## 3. Physical model and inherited artifacts

### 3.1. Model

3.1.1. The fixed model parameters are:

| Parameter | Value |
|---|---:|
| Sites | 4 |
| Integer rotation triple | 40, 9, 41 |
| Hop | 2 |
| Mass | 1 |
| Field | 2 |
| Ticks per height | 2 |
| Shots | 4096 |
| Reference denominator D | 1000000 |
| Initial vacuum basis | 5 |

3.1.2. Exact model bytes are ASCII QBMODEL1 followed by
eight U32 values in the order 4,40,9,41,2,1,2,2.

3.1.3. The 40-byte artifact in hexadecimal is:

    51424d4f44454c310400000028000000090000002900000002000000010000000200000002000000

3.1.4. model_digest = H(P_MODEL, model_bytes).

3.1.5. The mechanical reference-weight table in section 3.3
is authoritative for wire verification. An implementation
need not run a quantum simulation to reproduce the table.

### 3.2. Basis, charges and state roots

3.2.1. A four-bit basis index b uses bit n as site n, with
site zero the least significant bit.

3.2.2. The canonical neutral sequence N is:

    (3,5,6,9,10,12)

3.2.3. An admitted physical basis MUST belong to N.

3.2.4. For site n from zero through three, compute:

    bit_n = (b >> n) & 1
    q_n = ((1 - 2*bit_n) + (-1)^n) / 2

The division is exact.

3.2.5. Let L_-1 = 0 and L_n = sum(q_i for i=0..n)
for n = 0,1,2. Require total charge zero and -L_2 = q_3.

3.2.6. Canonical state bytes are the five U8 values:

    b, L_0+2, L_1+2, L_2+2, 0

3.2.7. The following exact table also defines the particle
and field-energy observables used for verification.

| b | State bytes, hex | particles(b) | field_energy(b) |
|---:|---|---:|---:|
| 3 | 0302010200 | 2 | 1 |
| 5 | 0502020200 | 0 | 0 |
| 6 | 0603020200 | 2 | 1 |
| 9 | 0902020300 | 2 | 1 |
| 10 | 0a03020300 | 4 | 2 |
| 12 | 0c03030300 | 2 | 3 |

3.2.8. The region identifier is exactly 32 bytes.

3.2.9. state_root(region_id,b) =
H(P_STATE, region_id || state_bytes(b)).

3.2.10. The state root does not include the evidence-chain tip,
height, histogram or provider identity.

### 3.3. Exact reference distribution

3.3.1. Use the row belonging to the current input basis.
Column order is the canonical neutral sequence.

| Input | 3 | 5 | 6 | 9 | 10 | 12 |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 534309 | 404554 | 27481 | 27481 | 5042 | 1133 |
| 5 | 165095 | 163543 | 221677 | 221677 | 164133 | 63875 |
| 6 | 112538 | 136620 | 279849 | 221834 | 127865 | 121294 |
| 9 | 112538 | 136620 | 221834 | 279849 | 127865 | 121294 |
| 10 | 74386 | 153622 | 221677 | 221677 | 80782 | 247856 |
| 12 | 1133 | 5042 | 27481 | 27481 | 494313 | 444550 |

3.3.2. Every row sums exactly to D.

3.3.3. The underlying exact rational two-tick probabilities are
quantized by multiplying by D, taking floors and distributing
the remaining units in descending order of exact fractional
remainder, with smaller basis winning a tie.

3.3.4. A reference implementation deriving the table independently
MUST reproduce every entry.

3.3.5. Do not derive probabilities from measured counts or
rounded decimal report values.

### 3.4. Manifest

3.4.1. The Manifest begins with the following header.

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII QBM1 |
| 4 | 4 | U32 shots |
| 8 | 4 | U32 circuit_count |

3.4.2. Starting at offset 12, each circuit occupies 37 bytes.

| Relative offset | Length | Field |
|---:|---:|---|
| 0 | 4 | U32 circuit_index |
| 4 | 1 | U8 input_basis |
| 5 | 32 | logical_circuit_digest |

3.4.3. Require exact total length 12 + 37*circuit_count.
Check the count against the available bytes before allocation.

3.4.4. Each circuit index MUST be unique. Each input basis
MUST belong to N. Every digest is exactly 32 bytes.

3.4.5. Preserve the supplied circuit order. Do not sort before
hashing or verification.

3.4.6. manifest_digest = H(P_MANIFEST, original_manifest_bytes).

3.4.7. Generic core initialization does not require exactly six
entries or a particular ordering. A REVEAL must satisfy both
the Manifest shot count and the fixed numerical shot count.

3.4.8. Registration A has the stronger requirements in section 10.

3.4.9. For Python typed starts accept a supported Manifest with
tuple or list of circuit entries. Each entry must be an exact
three-element tuple containing a U32 integer, U8 integer and
32-byte digest. Snapshot the entries into immutable tuples.

### 3.5. Genesis

3.5.1. Genesis is exactly 137 bytes.

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII QBG1 |
| 4 | 4 | U32 version 1 |
| 8 | 32 | seed |
| 40 | 32 | model_digest |
| 72 | 32 | manifest_digest |
| 104 | 32 | region_id |
| 136 | 1 | U8 vacuum basis 5 |

3.5.2. Require the exact approved model digest and the digest
of the supplied canonical Manifest.

3.5.3. genesis_hash = H(P_GENESIS, original_genesis_bytes).

3.5.4. Reject malformed Genesis, invalid Manifest or either
commitment disagreement as C5-GENESIS.

3.5.5. Changes to caller-held inputs after construction MUST
NOT change the admitted configuration.

### 3.6. Sidecars

3.6.1. A REVEAL requires exactly three immutable byte strings
in the following order.

| Name | Digest |
|---|---|
| logical | H(P_LOGICAL,logical) |
| executed | H(P_EXECUTED,executed) |
| calibration | H(P_CALIB,calibration) |

3.6.2. Hash the exact artifact bytes without parsing, newline
conversion, JSON reformatting or added length prefixes.

3.6.3. The core treats these artifacts as opaque bytes.
An experiment policy may impose stronger semantic requirements.

3.6.4. A correctly typed empty byte string is a byte string.
Its admissibility depends on its digest and applicable policy.

3.6.5. A FAIL carries no measurement Sidecars.

3.6.6. Missing containers, incorrect containers, missing or
additional members, and non-byte members are C5-SIDECAR.

3.6.7. Correctly framed artifact bytes with a digest disagreement
are C5-QUANTUM at the inherited constraint stage.

### 3.7. Embedded measurement Record

3.7.1. The inherited Record is exactly 543 bytes.

3.7.2. Its canonical struct, using standard little-endian sizes
without alignment, is:

    <4sI32sQ32s32s32s32s32s32s32s64s64sBI16IIQQQQB32sBI

3.7.3. The complete layout is:

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII QBL1 |
| 4 | 4 | U32 version 1 |
| 8 | 32 | parent_hash |
| 40 | 8 | U64 height |
| 48 | 32 | region_id |
| 80 | 32 | parent_state_root |
| 112 | 32 | model_digest |
| 144 | 32 | manifest_digest |
| 176 | 32 | logical_circuit_digest |
| 208 | 32 | executed_circuit_digest |
| 240 | 32 | calibration_digest |
| 272 | 64 | backend_name |
| 336 | 64 | job_id |
| 400 | 1 | U8 input_basis |
| 401 | 4 | U32 shots |
| 405 | 64 | sixteen consecutive U32 counts |
| 469 | 4 | U32 neutral_shots |
| 473 | 8 | U64 particle_sum |
| 481 | 8 | U64 field_energy_sum |
| 489 | 8 | U64 tv_numerator |
| 497 | 8 | U64 reference_denominator |
| 505 | 1 | U8 successor_basis |
| 506 | 32 | successor_state_root |
| 538 | 1 | U8 verdict |
| 539 | 4 | U32 circuit_index |

3.7.4. Each identifier consists of one through 64 printable
ASCII bytes in the inclusive range 0x20 to 0x7e followed by
zero bytes to a total width of 64.

3.7.5. Strip only trailing zero bytes when decoding. Reject an
empty decoded identifier, internal zero byte or nonprintable
byte. Preserve spaces and case.

3.7.6. Counts bin b occupies offsets 405+4*b through 408+4*b.
Bins are ordered by unsigned basis index zero through fifteen.

3.7.7. A provider receipt is the exact triple:

    (backend_name,job_id,circuit_index)

3.7.8. The embedded commitment is:

    record_hash = H(P_BLOCK, original_543_record_bytes)

3.7.9. Wire decoding checks magic, version, length, identifiers,
integer encoding and canonical re-encoding. Semantic fields
such as verdict and basis are checked later in admission order.

3.7.10. An invalid embedded decoder result is C5-RECORD.

### 3.8. Numerical acceptance

3.8.1. Let c[b] denote the original sixteen U32 counts.
Let w[b] denote section 3.3's row for the current input basis.

3.8.2. Compute the exact integers:

    S = sum(c[b] for b=0..15)
    M = sum(c[b] for b in N)
    A = sum(c[b]*particles(b) for b in N)
    B = sum(c[b]*field_energy(b) for b in N)
    V = sum(abs(D*c[b]-M*w[b]) for b in N)
    A_ref = sum(w[b]*particles(b) for b in N)

3.8.3. Reject numerical acceptance if any of the following
nonnegative quantities exceeds MAX64:

    S
    M
    A
    B
    V
    5*V
    5*abs(D*A-M*A_ref)
    M*D

3.8.4. Numerical PASS requires every inequality below.

    S == 4096
    M > 0
    5*M >= 4*S
    5*V <= M*D
    5*abs(D*A-M*A_ref) <= M*D

3.8.5. Equivalently, neutral shots must constitute at least
80 percent of all shots. Conditional total variation may
not exceed 0.10.

3.8.6. Floating-point approximations may appear in reports.
They MUST NOT determine admission.

3.8.7. A passing histogram need not contain the beacon-forced
successor. Its count in that bin may be zero.

3.8.8. The stored field-energy sum must match the recomputed B.
There is no separate field-energy threshold in this profile.

3.8.9. Incorrect stored statistics on numerically passing counts
are C5-QUANTUM at the inherited-constraint stage. A genuinely
nonpassing histogram is C5-ACCEPTANCE.

## 4. Chain-5 wire records and physical selection

### 4.1. Initialization

4.1.1. Unregistered start inputs are Genesis, Manifest,
pulse_lookup, start_pulse and stride.

4.1.2. For a core start require start_pulse in U64 and stride
in 1..MAX64. Invalid typed schedule fields are C5-SCHEDULE.
Validate these before the core Genesis and Manifest checks.

4.1.3. Let G be genesis_hash. The initial outer tip is:

    H(P_START5,G || LE64(start_pulse) || LE64(stride))

4.1.4. The initial inner quantum tip is G.

4.1.5. Initial basis is 5. Initial height, verified_blocks and
unverified_blocks are zero. Used receipts and history are empty.

4.1.6. A registered chain uses the exact same initial outer
formula. Its externally meaningful identity is:

    (registration_hash,outer_chain_tip)

4.1.7. Both members of this pair MUST be retained in every
registered state, replay result, authoritative log key and
primary claim.

4.1.8. The legacy initial outer tip alone does not identify a
registered beacon, policy or experiment.

4.1.9. Do not insert the QRG6 hash into the legacy outer start
formula. Legacy QRG5 bound-tip experiments remain separately
identified historical artifacts.

4.1.10. Registered opening obtains schedule parameters exclusively
from the validated Registration. Any override is C5-SCHEDULE.

### 4.2. Schedule and overflow

4.2.1. The selecting index at positive height h is:

    select_index(h) = start_pulse + h*stride

4.2.2. The first selecting pulse is start_pulse + stride.

4.2.3. Compute the next height as current_height + 1.
If current_height == MAX64, reject C5-OVERFLOW.

4.2.4. Before multiplying, require:

    h <= (MAX64-start_pulse) // stride

Failure is C5-OVERFLOW without a beacon lookup.

4.2.5. A core schedule can be valid at start and later run
out of representable indices. A registered schedule must fit
its complete horizon at registration admission.

4.2.6. No stored index, job label, wall clock, failure reason,
arrival order or producer decision can change this schedule.

### 4.3. Forced successor

4.3.1. The direct selector arguments are pulse_value, basis
and height, checked in that order.

4.3.2. Require exactly 64 immutable bytes or reject
C5-BEACON-FORMAT.

4.3.3. Require a genuine integer basis belonging to N or
reject C5-QUANTUM.

4.3.4. Require a genuine positive U64 height or reject C5-HEIGHT.
This includes a direct selector argument greater than MAX64.

4.3.5. Compute:

    d = H(P_SELECT5,pulse_value || LE64(height) || LE32(basis))
    j = unsigned_little_endian(d[0:8]) mod 1000000

4.3.6. Start a cumulative integer at zero. Traverse N in its
specified order, adding the current input row's weight for
each output basis. Select the first output whose cumulative
weight strictly exceeds j.

4.3.7. Zero-weight outputs cannot be selected.

4.3.8. No additional data may enter this hash.

4.3.9. For uniform 64-bit digest prefixes the total variation
distance of the residue distribution from uniform is bounded
by D/(4*2^64). This statement is conditional on the assumed
digest distribution.

4.3.10. Physical selection uses only the specified reference
weights. Do not use inherited histogram-selection logic.

### 4.4. REVEAL

4.4.1. REVEAL is exactly 664 bytes.

4.4.2. Canonical struct:

    <4sIB32sQQ64s543s

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII QCR5 |
| 4 | 4 | U32 version 1 |
| 8 | 1 | U8 kind 1 |
| 9 | 32 | prev_head |
| 41 | 8 | U64 height |
| 49 | 8 | U64 select_index |
| 57 | 64 | select_value |
| 121 | 543 | Original embedded Record |

4.4.3. Its outer commitment is:

    H(P_REVEAL5,original_664_bytes)

4.4.4. Its inner commitment is the original embedded Record
hash in section 3.7.

4.4.5. The REVEAL contains the original evidence. Replacing
its successor or another field before validation or commitment
is forbidden.

### 4.5. FAIL

4.5.1. FAIL is exactly 129 bytes.

4.5.2. Canonical struct:

    <4sIB32sQQ64sII

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII QCF5 |
| 4 | 4 | U32 version 1 |
| 8 | 1 | U8 kind 2 |
| 9 | 32 | prev_head |
| 41 | 8 | U64 height |
| 49 | 8 | U64 select_index |
| 57 | 64 | select_value |
| 121 | 4 | U32 reason_code |
| 125 | 4 | U32 successor_basis |

4.5.3. Its outer commitment and new inner quantum tip are both:

    H(P_FAIL5,original_129_bytes)

4.5.4. All U32 reason codes are permitted by unregistered core
replay. Reason zero denotes ordinary failure.

4.5.5. Registration A permits only zero.

4.5.6. A reason code is evidence supplied by a producer.
It does not establish an external cause.

4.5.7. FAIL never creates a new selecting opportunity for the
height being closed.

## 5. Admission

### 5.1. Byte-level order

5.1.1. Append an ordered pair of original outer bytes and either
the required Sidecars or absence.

5.1.2. Apply the following checks in order, stopping at the
first failure.

| Step | Check | Failure |
|---:|---|---|
| 1 | Exact immutable bytes, at least four bytes | C5-FORMAT |
| 2 | Recognized QCR5 or QCF5 magic | C5-KIND |
| 3 | Exact recognized length, version, kind, canonical form | C5-FORMAT |
| 4 | Next height representable | C5-OVERFLOW |
| 5 | Stored outer height equals next height | C5-HEIGHT |
| 6 | Registered height within admitted horizon | C6-HORIZON |
| 7 | Scheduled index representable | C5-OVERFLOW |
| 8 | Original prev_head equals current outer tip | C5-PARENT |
| 9 | Original select_index equals computed index | C5-SELECT-INDEX |
| 10 | Resolve the computed index once | Section 5.2 |
| 11 | Original select_value equals resolved value | C5-BEACON-MISMATCH |
| 12 | Kind-specific Sidecars framing | C5-SIDECAR |
| 13 | Kind-specific validation | Sections 5.3–5.4 |
| 14 | Prepare complete new state and original commitments | Section 5.6 |
| 15 | Atomically publish new admitted state | Section 5.6 |

5.1.3. The registered horizon check follows stored height and
precedes scheduled-index arithmetic.

5.1.4. A recognized magic with an incorrect kind byte is a
format defect. A historical COMMIT, registration or unknown
advancing magic is a kind defect.

5.1.5. No early wrapper check may pre-empt a preceding byte rule.

5.1.6. Every later-rule test must satisfy preceding rules unless
it intentionally checks compound rejection precedence.

### 5.2. Beacon resolution

5.2.1. Resolve the computed selecting index once per admission
that reaches the resolution step.

5.2.2. A successful resolution returns exactly 64 immutable
bytes. Retain this immutable value through selection, checking
and commitment.

5.2.3. Resolution outcomes are:

| Condition | Identifier |
|---|---|
| PulseMissing or fixture KeyError | C5-PULSE-MISSING |
| Authenticated conflicting values | C5-BEACON-CONFLICT |
| Authentication failure | C5-BEACON-AUTH |
| Other operational exception | C5-BEACON-ERROR |
| Wrong returned type or width | C5-BEACON-FORMAT |
| Stored value differs from valid resolution | C5-BEACON-MISMATCH |

5.2.4. Only explicit PulseMissing and KeyError represent
missingness in the Python adapter interface.

5.2.5. An arbitrary LookupError, including IndexError, is an
operational error unless it is one of the two specified
missingness outcomes.

5.2.6. Adapter implementers MUST translate internal dictionary
errors that indicate operational defects before exposing them
as public lookup results.

5.2.7. Missing archive files and I/O failures are operational
errors. An absent pulse in a readable archive is missingness.

5.2.8. Missingness, authentication failure or conflict prevents
both REVEAL and FAIL.

5.2.9. Do not select an adjacent index, reuse an earlier value,
substitute a producer value or change the registered source.

5.2.10. An authenticated conflict also enters the persistent
suspension procedure in section 8.

5.2.11. Any earlier rejection prevents resolution. A later
rejection does not authorize another resolution for that same
admission operation.

### 5.3. REVEAL admission

5.3.1. At common framing require the exact Sidecars container
with three immutable byte strings. Check member types before
parsing the embedded Record.

5.3.2. Apply the following kind-specific rules in order.

| Step | Check | Failure |
|---:|---|---|
| 1 | Decode exact original embedded Record | C5-RECORD |
| 2 | Embedded height equals outer height | C5-HEIGHT |
| 3 | Embedded parent equals current inner quantum tip | C5-PARENT |
| 4 | Receipt is absent from used set | C5-JOB-REUSED |
| 5 | Recompute section 3.8 and require PASS | C5-ACCEPTANCE |
| 6 | Original verdict equals 1 | C5-VERDICT |
| 7 | Original successor equals forced basis | C5-SUCCESSOR |
| 8 | Original successor root equals forced state root | C5-SUCCESSOR-ROOT |
| 9 | Remaining inherited constraints | C5-QUANTUM |

5.3.3. Use the current admitted basis for the reference-weight
row. Never allow an unvalidated embedded input basis to choose
the row.

5.3.4. The remaining inherited constraints require all of:

    record.region_id == genesis.region_id
    record.model_digest == genesis.model_digest
    record.manifest_digest == genesis.manifest_digest
    record.parent_state_root == state_root(region_id,current_basis)
    record.input_basis == current_basis

5.3.5. Look up the exact circuit index in the committed Manifest.
Require a matching input basis and committed logical digest.

5.3.6. Recompute all three Sidecar digests and require exact
equality with the three original stored digests.

5.3.7. Require all of:

    record.shots == manifest.shots == S
    record.neutral_shots == M
    record.particle_sum == A
    record.field_energy_sum == B
    record.tv_numerator == V
    record.reference_denominator == 1000000

5.3.8. The original forced successor and its original root have
already been checked. Do not apply the historical requirement
that the successor was measured.

5.3.9. An implementation may internally reuse an inherited
validator through a temporary value only after validating the
original chain-5 successor and root.

5.3.10. A temporary inherited-validation representation MUST
NOT enter a tip, archive, receipt set or accepted record.

5.3.11. Independent verifiers may directly implement sections
5.3.2–5.3.8 without implementing the old histogram selector.

### 5.4. FAIL admission

5.4.1. At common framing require absence of measurement Sidecars.

5.4.2. Require the reason code to satisfy the admitted experiment
profile. Failure is C5-REASON.

5.4.3. Require the stored U32 successor to equal the forced
successor. Failure is C5-SUCCESSOR.

5.4.4. A FAIL supplies no histogram, verdict, measurement root
or consumed receipt.

5.4.5. Registered policy compliance is additionally assessed
under section 10. A valid core FAIL cannot disguise a registered
integrity violation.

### 5.5. Typed builders

5.5.1. Typed serialization of an invalid outer field is
C5-FORMAT before packing.

5.5.2. The REVEAL builder first validates the supplied embedded
byte string's exact immutable type and 543-byte length.
Failure is C5-FORMAT without lookup.

5.5.3. A correctly sized embedded byte string with invalid
embedded encoding is checked at the embedded decoding stage
and produces C5-RECORD.

5.5.4. The FAIL builder first validates that its supplied reason
is a genuine U32 integer. Failure is C5-REASON without lookup.

5.5.5. Builder ingress checks precede next-height, horizon,
scheduled-index and environmental work.

5.5.6. After ingress check next-height representability,
registered horizon and scheduled-index representability,
in that order.

5.5.7. Resolve the validated computed index once. Construct
a new canonical outer record and serialize it once.

5.5.8. Submit those exact newly serialized bytes to the common
admission kernel. The kernel may receive the builder's private
immutable resolution snapshot bound to the computed index.

5.5.9. No public API may supply an unverified resolution snapshot
to bypass the adapter.

5.5.10. The builder and byte replay of the same valid record
and artifacts in the same environment MUST produce identical
complete admitted states.

5.5.11. A builder does not repair a caller-submitted outer record.
Submitted outer bytes always use section 5.1.

### 5.6. State transition and atomicity

5.6.1. For every successful admission set:

    height_new = height_old + 1
    basis_new = forced_successor
    history_new = history_old followed by
                  (height_new,basis_new,is_reveal)

5.6.2. For REVEAL set:

    inner_tip_new = H(P_BLOCK,original_record)
    outer_tip_new = H(P_REVEAL5,original_outer)
    used_new = used_old union {receipt}
    verified_new = verified_old + 1
    unverified_new = unverified_old

5.6.3. For FAIL set:

    f = H(P_FAIL5,original_outer)
    inner_tip_new = f
    outer_tip_new = f
    used_new = used_old
    verified_new = verified_old
    unverified_new = unverified_old + 1

5.6.4. Preserve all immutable configuration and registered
identity through either transition.

5.6.5. At every accepted height require:

    height == verified_blocks + unverified_blocks
    len(history) == height
    len(used) == verified_blocks

5.6.6. Receipt consumption persists across FAILs.

5.6.7. The embedded parent of a REVEAL immediately following
a FAIL is the FAIL hash.

5.6.8. Prepare the entire new state before publication.
Any rejection, decoder fault, policy failure or persistence
failure preserves the previous admitted state.

5.6.9. Persistent implementations MUST atomically commit the
new state and corresponding original evidence, or recover
the preceding complete admitted state.

5.6.10. C5-ATOMIC is a conformance-invariant label. It does
not replace the rejection that exposed the atomicity failure.

5.6.11. C5-CANONICAL is a conformance-invariant label for
independently demonstrated original-byte violations.
Ordinary outer decoding defects use C5-FORMAT and embedded
decoding defects use C5-RECORD.

5.6.12. Distinct accepted evidence bytes must produce commitments
to those actual bytes, subject to ordinary hash collision
assumptions.

5.6.13. Different evidence tips do not themselves demonstrate
different physical trajectories.

### 5.7. Replay

5.7.1. Core replay takes Genesis, Manifest, ordered original
record/Sidecar pairs, pulse lookup, start_pulse and stride.

5.7.2. Registered replay takes Genesis, Manifest, original QRG6
bytes, descriptor bytes, policy bytes, registration evidence,
ordered record/Sidecar pairs and the approved authenticated
adapter.

5.7.3. Start once and process each supplied pair in order using
the same byte-admission kernel.

5.7.4. Stop at the first rejection. Do not skip invalid records,
automatically convert a rejected REVEAL into FAIL or try a
different pulse.

5.7.5. Report the accepted prefix, failing input position and
exact rejection identifier.

5.7.6. Independent replay compares both tips, physical basis,
history, verification flags, counters, used receipts and
applicable registration-qualified identity at every height.

5.7.7. An independently reconstructible scheduled trajectory
may continue beyond an incomplete admitted history. Report
the two trajectories separately.

## 6. Strict registration

### 6.1. QRG6 encoding

6.1.1. The canonical strict Registration is exactly 232 bytes.

6.1.2. Canonical struct:

    <4sI32s32s32sQQQQ64s32s

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII QRG6 |
| 4 | 4 | U32 version 1 |
| 8 | 32 | experiment_id |
| 40 | 32 | beacon_id |
| 72 | 32 | genesis_hash |
| 104 | 8 | U64 start_pulse |
| 112 | 8 | U64 stride |
| 120 | 8 | U64 horizon |
| 128 | 8 | U64 anchor_index |
| 136 | 64 | anchor_value |
| 200 | 32 | policy_digest |

6.1.3. There are no optional fields, alignment bytes or
extensions in version 1.

6.1.4. Compute:

    registration_hash = H(P_REG6,original_registration_bytes)
    beacon_id = H(P_BEACON6,exact_descriptor_bytes)
    policy_digest = H(P_POLICY6,exact_policy_bytes)

6.1.5. The registration decoder MUST distinguish syntactic
representability from semantic validity. An encoded zero
stride or horizon remains a decodable U64 value.

6.1.6. Legacy QRG5 is a separate 200-byte historical format
without policy_digest. Its records and hash domain are not
valid strict registrations.

6.1.7. A QRG6 artifact submitted to chain advancement is C5-KIND.

### 6.2. Identity and configuration

6.2.1. experiment_id MUST be exactly 32 nonzero-as-a-whole
bytes allocated under the approved experiment namespace.

6.2.2. An authoritative public registry MUST associate each
experiment_id with exactly one registration_hash.

6.2.3. Identical delivery under an existing identity is
idempotent. Different registration bytes under that identity
are a conflict.

6.2.4. Registry uniqueness must be durable and enforced during
opening, independently of whether the producer voluntarily
uses a local registration book.

6.2.5. Preserve a census of related experiments, including
abandoned, failed and superseded registrations.

6.2.6. A new identifier does not erase a prior experiment.

6.2.7. Require registration.genesis_hash to equal the supplied
canonical Genesis hash.

6.2.8. Require:

    0 <= start_pulse <= MAX64
    1 <= stride <= MAX64
    1 <= horizon <= MAX64
    horizon <= (MAX64-start_pulse) // stride

6.2.9. After validating the bounds define:

    first_select = start_pulse + stride
    final_select = start_pulse + horizon*stride

6.2.10. Complete-horizon arithmetic MUST precede every anchor
or selecting lookup.

6.2.11. Require 0 <= anchor_index < first_select. Apply any
stronger index rule of the approved beacon profile.

6.2.12. A registered state MUST retain its validated Registration
and independently verified configuration or an immutable
equivalent derived from their exact bytes.

6.2.13. After admission, configuration changes require a new
registration and census entry. The original history remains.

### 6.3. Policy

6.3.1. ExperimentPolicy is an exact published byte artifact
whose encoding and semantic interpretation are frozen together.

6.3.2. An approved policy profile MUST specify the decoder,
required fields, allowed values and semantic checks. A matching
digest alone is insufficient.

6.3.3. At minimum the policy binds:

- Contract and implementation versions.
- Experiment ID, purpose, horizon and stopping rule.
- Descriptor approval and applicable beacon profile.
- Hardware backend and authorized submission scope.
- Logical circuits, transpilation and execution settings.
- Shot count, bit-order mapping and numerical acceptance.
- Timing sources and measurement windows.
- Attempt identity, complete accounting and retry rules.
- Provider authentication and independent audit procedure.
- Attempt artifact encoding and verification.
- Authoritative public log and trust roots.
- Publication deadlines and reporting deadline.
- Failure classification, withdrawal and reporting rules.
- Required conformance evidence.

6.3.4. The approved hardware profile is Registration A.
Its experiment-specific artifact encoding, trust roots,
backend and dates remain freeze inputs.

6.3.5. Any deterministic synthetic policy used for conformance
must identify its test-only evidence and authorization rules.
It cannot establish a hardware claim.

6.3.6. Unrecognized or semantically inconsistent policy profiles
are C6-REG-POLICY.

### 6.4. Registration admission order

6.4.1. Apply the following ordered validation sequence.

| Step | Condition | Failure |
|---:|---|---|
| 1 | Registration abstraction, length, magic, version and canonical bytes | C6-REG-FORMAT |
| 2 | Nonzero valid experiment identity syntax | C6-REG-ID |
| 3 | Canonical Genesis, Manifest and model | C5-GENESIS |
| 4 | Registration Genesis commitment | C6-REG-GENESIS |
| 5 | Schedule semantics and full horizon | C6-REG-SCHEDULE |
| 6 | Descriptor encoding and committed digest | C6-REG-BEACON |
| 7 | ExperimentPolicy encoding and committed digest | C6-REG-POLICY |
| 8 | Independent descriptor approval | C6-REG-BEACON |
| 9 | Approved policy profile and semantic compatibility | C6-REG-POLICY |
| 10 | Anchor index, authentication and equality | C6-REG-ANCHOR |
| 11 | Authorized namespace allocation | C6-REG-ID |
| 12 | Registry association or duplicate conflict | C6-REG-DUPLICATE |
| 13 | Authenticated public publication proof | C6-REG-PUBLICATION |
| 14 | Prospective ordering | C6-REG-PROSPECTIVE |
| 15 | Registration-specific hardware eligibility | C6-REG-POLICY |

6.4.2. Format rejection includes malformed typed fields before
serialization. Encoded zero stride or horizon is
C6-REG-SCHEDULE.

6.4.3. Apply all descriptor and policy checks to independently
obtained original bytes.

6.4.4. The adapter MUST be authorized for the exact descriptor
and anchor specified by this Registration.

6.4.5. Require the authenticated anchor lookup to return exactly
64 immutable bytes equal to registration.anchor_value.

6.4.6. Missing, malformed, mismatched or unauthenticated anchor
evidence is C6-REG-ANCHOR. Operational inability to perform
authentication must be recorded separately and cannot clear
the registration.

6.4.7. An independently established authenticated conflict
also triggers suspension under section 8.

6.4.8. Independent registration infrastructure failures cannot
be converted into registration success.

6.4.9. All checkers MUST use the same rejection order for
compound defects.

6.4.10. Opening a registered chain with a mutable or unvalidated
registration substitute is forbidden. The opening operation
must establish its own validated immutable state.

### 6.5. Publication and ordering

6.5.1. Public registration evidence must authenticate the exact
registration_hash and public availability of the committed
artifacts.

6.5.2. The proof MUST identify:

- Approved registry or log identity.
- Experiment identity.
- Registration hash.
- Descriptor and policy identities.
- Public availability event.
- Anchor identity and authenticated output.
- First selecting identity and authenticated output.
- Event ordering or independently supported time bounds.
- Signature, inclusion and consistency evidence required by
  the approved publication mechanism.

6.5.3. A self-declared Git author date, local timestamp, file
creation time, commit hash alone or producer assertion is
insufficient.

6.5.4. Require:

    anchor_release <= registration_publication
    registration_publication < first_select_release

6.5.5. Where authenticated event ordering is available, verify
the ordering directly.

6.5.6. For independently authenticated closed uncertainty
intervals [A_min,A_max], [R_min,R_max] and [F_min,F_max],
require:

    A_max <= R_min
    R_max < F_min

6.5.7. Equality at the first selecting release is late.
Overlap of uncertain publication and first-release bounds does
not establish prospectivity.

6.5.8. An authentic anchor may establish that construction could
not ordinarily precede knowledge of its value. It cannot
establish when the completed Registration was publicly released.

6.5.9. A witness's first observation alone does not prove that
the selecting pulse could not have been known earlier.

6.5.10. Prospective initialization before the first pulse may
remain provisional. No registered advancement or primary claim
is cleared until the ordering evidence is established.

6.5.11. Missing publication proof is C6-REG-PUBLICATION when
final admission is requested. Failed prospective ordering is
C6-REG-PROSPECTIVE.

6.5.12. A trusted external integration may define a scalar
index internally only after verifying the necessary evidence.
A producer-supplied scalar cannot substitute for that evidence.

## 7. BND1 authenticated beacon profile

### 7.1. Scope and descriptor

7.1.1. BND1 specifies offline verification of the deployed
NIST Randomness Beacon 2.0 pulse representation using one
independently pinned RSA public key.

7.1.2. Descriptor canonical prefix:

    <4sIQQQ64sH

| Offset | Length | Field |
|---:|---:|---|
| 0 | 4 | ASCII BND1 |
| 4 | 4 | U32 version 1 |
| 8 | 8 | U64 chain_index |
| 16 | 8 | U64 not_before |
| 24 | 8 | U64 not_after |
| 32 | 64 | SHA-512 of exact certificate DER |
| 96 | 2 | U16 modulus width k |
| 98 | k | Unsigned RSA modulus, big-endian |

7.1.3. Require positive chain_index, not_before <= not_after,
and inclusive UTC Unix-second validity bounds.

7.1.4. Require k = 256 or 512. The modulus must be odd and
have exactly 2048 or 4096 significant bits respectively.

7.1.5. Descriptor length is exactly 98+k bytes.

7.1.6. The public exponent is 65537.

7.1.7. Independently approve the descriptor bytes, modulus,
certificate fingerprint, chain and validity bounds together.
Verify the claimed key/certificate binding through the approved
external trust procedure.

7.1.8. The adapter does not infer trust from an archive-supplied
certificate and does not itself implement X.509 path discovery.

7.1.9. BND1 permits no automatic key rotation. A changed key
requires a separately approved descriptor and registration.

7.1.10. Every pulse used for the registration must fall within
the approved descriptor's validity and operational profile.

7.1.11. Beacon ID is H(P_BEACON6,descriptor_bytes).

### 7.2. Identity and archive

7.2.1. The fixed endpoint namespace is:

    https://beacon.nist.gov/beacon/2.0

7.2.2. The canonical primary URI is the namespace followed by:

    /chain/{chainIndex}/pulse/{pulseIndex}

Use positive decimal integers without leading zeroes.

7.2.3. The selecting index is the provider's pulseIndex.
For this normal-operation profile require pulseIndex >= 2.

7.2.4. The canonical 64-byte selecting value is the decoded
and authenticated outputValue.

7.2.5. The evidence snapshot is UTF-8 JSON of at most
67108864 bytes.

7.2.6. Its root contains exactly:

| Field | Value |
|---|---|
| version | Integer 1 |
| beacon_id | 32 bytes in hex |
| certificate_der | Nonempty DER bytes in hex |
| pulses | Array of raw inner pulse objects |

7.2.7. Reject duplicate object keys, extra fields, invalid
UTF-8 and improperly typed fields.

7.2.8. The registered independently supplied beacon_id,
the descriptor hash and archive beacon_id must agree.

7.2.9. SHA512(decoded certificate_der) must equal the descriptor
certificate fingerprint.

7.2.10. Archive object key order and pulse-array order are
irrelevant. Repeated identical normalized pulses are idempotent.

7.2.11. The archive contains inner pulse objects directly,
without an outer API response wrapper.

7.2.12. Read the bounded snapshot once. The resulting adapter
is immutable and performs no network or filesystem lookup
during pulse resolution.

7.2.13. Refreshing the archive creates a new verified snapshot.

### 7.3. Pulse fields

7.3.1. Require exactly the following fields on each pulse.

| Field | Required interpretation |
|---|---|
| uri | Exact primary URI |
| version | String 2.0 |
| cipherSuite | U32 zero |
| period | U32 60000 |
| certificateId | 64-byte hex fingerprint |
| chainIndex | U64 descriptor chain |
| pulseIndex | U64 provider index |
| timeStamp | Exact UTC minute string |
| localRandomValue | 64-byte hex |
| external | Object specified below |
| listValues | Five ordered reference objects |
| precommitmentValue | 64-byte hex |
| statusCode | U32 |
| signatureValue | k-byte hex |
| outputValue | 64-byte hex |

7.3.2. timeStamp has exact ASCII shape:

    YYYY-MM-DDTHH:MM:00.000Z

Require a valid UTC calendar time within descriptor bounds.

7.3.3. external has exactly sourceId, statusCode and value.
sourceId and value decode to 64 bytes each. statusCode is U32.

7.3.4. listValues has exactly five entries, ordered:

    previous, hour, day, month, year

7.3.5. Each reference has exactly uri, type and value.
Require its type to equal the designated position.

7.3.6. Each referenced URI must identify the same chain,
a positive U64 target index smaller than the current index
and the canonical decimal representation.

7.3.7. The previous target index equals pulseIndex minus one.

7.3.8. Each reference value decodes to exactly 64 bytes.

7.3.9. certificateId must equal the pinned descriptor fingerprint.

### 7.4. Signed message

7.4.1. For a byte string x define:

    frame(x) = BE32(len(x)) || x

7.4.2. Use the exact following message M in the listed order.
Strings are ASCII. All hex fields contribute decoded bytes.
No field names, JSON formatting, delimiters or terminal
zeroes are included.

    frame(uri)
    || frame(ASCII "2.0")
    || BE32(cipherSuite)
    || BE32(period)
    || frame(certificateId)
    || BE64(chainIndex)
    || BE64(pulseIndex)
    || frame(timeStamp)
    || frame(localRandomValue)
    || frame(external.sourceId)
    || BE32(external.statusCode)
    || frame(external.value)
    || frame(previous.value)
    || frame(hour.value)
    || frame(day.value)
    || frame(month.value)
    || frame(year.value)
    || frame(precommitmentValue)
    || BE32(statusCode)

7.4.3. The five ordered historical hash values are signed.
The historical URI and type metadata are validated structurally
and by available history. They are not separately appended
to M.

7.4.4. The primary URI and timestamp are signed as their exact
ASCII strings.

### 7.5. Signature and output verification

7.5.1. Interpret signatureValue as an unsigned big-endian
integer s in exactly k bytes. Require s < modulus.

7.5.2. Compute:

    actual = I2OSP(pow(s,65537,modulus),k)

I2OSP emits exactly k big-endian bytes with leading zeroes.

7.5.3. Let digest_info be the following hexadecimal prefix
followed by SHA512(M):

    3051300d060960864801650304020305000440

7.5.4. Let pad = k - len(digest_info) - 3.
Require pad >= 8.

7.5.5. Require the entire recovered encoding to equal:

    00 01 || FF repeated pad times || 00 || digest_info

7.5.6. Require:

    SHA512(M || exact_signature_bytes) == outputValue

7.5.7. A matching output hash without a valid RSA signature
does not authenticate the pulse.

7.5.8. Under the normal-only profile require statusCode = 0,
external.statusCode = 0 and both external.sourceId and
external.value entirely zero.

7.5.9. Reject unsupported operational states as authentication
or profile failures.

### 7.6. Historical linkage

7.6.1. Authenticate the supplied snapshot's pulse objects.
Malformed or unauthenticated evidence quarantines the snapshot.

7.6.2. Two independently authenticated distinct outputs for
the same chain and index constitute BeaconConflict.

7.6.3. An unauthenticated competing value is BeaconAuthError.
It does not establish an authenticated conflict.

7.6.4. Repeated equal outputs with inconsistent normalized
metadata are invalid evidence.

7.6.5. For each supplied pair of adjacent indices require:

    current.seconds - previous.seconds == 60
    current.previous.value == previous.outputValue
    SHA512(current.localRandomValue)
        == previous.precommitmentValue

7.6.6. For every historical target present in the archive,
require its output to equal the reference value.

7.6.7. For hour, day, month and year use the first 13, 10, 7
and 4 characters respectively of the UTC timestamp as the
corresponding bucket identity.

7.6.8. If the preceding pulse occurs on the first minute of
the applicable UTC bucket, the current skip reference must
identify that preceding pulse and output.

7.6.9. If the two preceding consecutive pulses are in the same
applicable bucket, the corresponding current and previous
skip-reference index/value pairs must agree.

7.6.10. Where a skip target and its relevant preceding pulse
are available, require the target to share the applicable
bucket with that preceding pulse.

7.6.11. Historical targets outside available evidence are not
independently reconstructed. Report this limitation.

7.6.12. Registered replay supplies first_index = anchor_index.

7.6.13. Define a usable interval as the complete contiguous
verified prefix beginning at first_index.

7.6.14. Require every intermediate provider pulse through each
used selecting index, including indices skipped by stride.

7.6.15. After an absent index all later indices remain unavailable
until the gap is supplied and verified.

7.6.16. A genuine abnormal operational interval cannot be
silently converted into a normal contiguous interval.

7.6.17. Extra historical evidence may be supplied for checking
skip references.

### 7.7. Beacon adapter outcomes

7.7.1. Apply the following mapping on lookup.

| Condition | Adapter result | Chain result |
|---|---|---|
| Verified usable pulse | 64 immutable bytes | Continue |
| Missing requested or intermediate pulse | PulseMissing | C5-PULSE-MISSING |
| Authenticated disagreement | BeaconConflict | C5-BEACON-CONFLICT |
| Invalid structure, signature, key, link or status | BeaconAuthError | C5-BEACON-AUTH |
| Missing archive or operational failure | Operational exception | C5-BEACON-ERROR |
| Malformed returned value | Invalid return | C5-BEACON-FORMAT |
| Valid value differs from submitted value | Valid return | C5-BEACON-MISMATCH |

7.7.2. Descriptor mismatch or unapproved trust at registration
is C6-REG-BEACON.

7.7.3. Invalid anchor authentication is C6-REG-ANCHOR.

7.7.4. A snapshot with a recognized authentication fault or
conflict MUST NOT serve unaffected values as though the
snapshot had passed.

7.7.5. Snapshot verification may occur before admission.
Exactly one logical resolution remains required at the
scheduled-index admission step.

7.7.6. A signed provider timestamp authenticates the provider's
statement. Separate evidence establishes public release time.

### 7.8. Historical conformance window

7.8.1. Preserve the candidate historical fixture:

    experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json

7.8.2. Its candidate descriptor uses:

    chain_index = 2
    not_before = 1792540800
    not_after = 1805587199
    exponent = 65537
    modulus_width = 512
    descriptor_length = 610

7.8.3. Candidate certificate fingerprint:

    5b6386e6ac8a993bac8d99d6549deda44af82f2fa4a0e9c0025b6474ab0cbfcab67bfff264fda41aac003b0c9ee7fb77d2938dc0f286fb73cc8fa79864ec0c18

7.8.4. Candidate beacon_id:

    ae2fc7e88420a17f75bb9dc7a6ae5312ce8409b2816600bae536317ae6a7953b

7.8.5. The historical fixture's certificate_der_hex,
modulus_hex, not_before, not_after and pulses fields supply
the raw test data. Convert its certificate_der_hex into the
certificate_der field of the section 7.2 evidence envelope,
using the reconstructed descriptor's beacon_id.

7.8.6. Expected first output at index 2066072:

    3f81638c500bb0709ad00e0d00e4180d8fbdf50ddd3428bc5c6336502fbd3f16ee6f4ac606c6a523822e6fa37c443c5d37ccc704a1c80073e72b95e2fa6a59fa

7.8.7. Expected last output at index 2066091:

    457778a0a4f69d4e5f114bd1c0638f4973c54bad4e2f30e219b926391524807e6149fb6eaecb304b6beca64f066d1058eea5b1a183c74846884deee8db819491

7.8.8. Verify all twenty signatures and outputs and all
nineteen adjacent links offline.

7.8.9. These values are historical conformance inputs.
They do not independently approve a future trust root,
establish prospective registration or prove a hardware run.

## 8. Trust, suspension and evidence authority

8.1. Physical non-steering is conditional on a fixed initial
basis, fixed schedule, common canonical pulse values and
the specified deterministic successor rule.

8.2. Under these conditions, two admitted histories agree
on physical basis at every common height by induction.
The initial basis agrees. Equal input bases, heights and
pulses imply equal forced successors.

8.3. This property does not guarantee that either history
will be published or complete.

8.4. Registration authority must prevent retrospective schedule
choice and preserve the experiment census.

8.5. BND1 assumes appropriate behavior of NIST's signing
infrastructure and randomness generation, subject to the
approved trust policy.

8.6. Authentication alone does not prove unbiased generation,
absence of early disclosure, immunity to withholding or
availability.

8.7. The producer may select evidence labels, qualifying
histograms and publication opportunities under unconstrained
core replay. Evidence-chain tips therefore remain unsuitable
as manipulation-resistant downstream randomness.

8.8. A downstream randomness integration must specify independent
domain separation, permissible inputs and manipulation
assumptions.

8.9. Independent observers MUST archive overlapping beacon
evidence and compare authenticated results.

8.10. No offline snapshot can detect all evidence omitted
from its input.

8.11. A subsequently established authenticated conflict MUST
suspend every affected registration, including previously
admitted histories dependent on the disputed value.

8.12. Record the affected beacon identity, pulse identity,
conflicting evidence, affected registrations and discovery
event in a separately durable suspension record.

8.13. A restarted process, a successful retry or an older clean
snapshot cannot erase the suspension.

8.14. Pending independently approved resolution, do not admit
further affected registered advancement or claim clearance.

8.15. Retain the previously accepted ledger state as evidence.
Suspension does not rewrite or delete its records.

8.16. An authoritative experiment log MUST establish which
evidence history is the registered history. Multiple valid
core histories can share a physical trajectory.

8.17. Core hashes do not supply consensus, trusted publication
order or external receipt authenticity.

8.18. Measurement provenance requires the independent provider
or audit mechanism frozen by the experiment policy.

8.19. The full physical trajectory and the VERIFIED subset
must be reported separately.

## 9. Verification status and statistical interpretation

9.1. VERIFIED means an admitted REVEAL satisfying the stated
core evidence and numerical conditions.

9.2. VERIFIED alone does not establish that a quantum processor
produced the histogram.

9.3. UNVERIFIED means an admitted FAIL. It advances the physical
basis using the same scheduled selection rule.

9.4. A missing closure, rejected record, suspended registration
or missing pulse is not an admitted UNVERIFIED block.

9.5. Retain separate counts of admitted VERIFIED, admitted
UNVERIFIED and nonadmitted heights.

9.6. A selectively published VERIFIED subset may have a severely
biased transition distribution.

9.7. Given full-trajectory target share p and verified fraction
v > 0, the possible VERIFIED-subset target share lies between:

    max(0,(p+v-1)/v)
    min(1,p/v)

9.8. If no heights are verified, the VERIFIED-subset target
share is undefined. Represent it as null or a clearly labeled
equivalent.

9.9. Report empirical counts and denominators. Do not present
the analytic selection bound as a measured hardware result.

9.10. Successive transitions depend on the changing input basis.
Do not analyze a multi-height trajectory as independent vacuum
trials sharing a single transition probability.

9.11. Hardware acceptance measurements and beacon-selected
physical transitions answer separate scientific questions.

## 10. Registration A

### 10.1. Purpose and freeze

10.1.1. Status is NOT FROZEN.

10.1.2. The primary objective is independently reproducible
prospective registration and replay of twenty consecutive
scheduled heights with at least eighteen qualifying first-attempt
hardware REVEALs.

10.1.3. Fix the following before execution:

- Experiment identity and census.
- Exact Genesis, Manifest and model commitments.
- Approved descriptor, trust roots and archive policy.
- Schedule, anchor, horizon and registration evidence.
- Named backend and authorized submission scope.
- Provider authentication and independent auditor.
- Logical circuit and transpilation artifacts.
- Attempt encoding and complete provider-log policy.
- Authoritative public experiment log.
- Timing, publication and reporting evidence policies.

10.1.4. No backend, date, service availability or trust-root
approval is silently chosen by this document.

10.1.5. The approved Manifest must contain exactly one eligible
designated circuit for each basis 3,5,6,9,10,12 with 4096 shots.

10.1.6. Require horizon 20, four sites, two ticks and initial
vacuum 5. Use the exact section 3 model and acceptance rule.

10.1.7. Do not substitute circuits based on observed device
performance. Freeze the mapping and calibration collection
policy and retain the calibration applicable to each job.

10.1.8. Verify full-horizon representability and a schedule
capable of accommodating the measurement and closing windows.

10.1.9. Pass the independent implementation, mutation,
steering, registration and authentication gates in sections
11 and 12 before registered hardware execution.

### 10.2. Measurement window

10.2.1. Let T_0 be the independently authenticated registration
publication event.

10.2.2. Let T_h be the independently authenticated public
release of the selecting pulse at height h.

10.2.3. The eligible measurement window is:

    [T_(h-1),T_h)

10.2.4. At height h use the input basis independently determined
by the scheduled trajectory through height h-1.

10.2.5. The eligible job must be submitted no earlier than
window opening, use the designated circuit and execute the
frozen 4096 shots.

10.2.6. The completed measurement and its evidence commitment
must precede window closing. Equality at closing is late.

10.2.7. With uncertain times require independently proved
event ordering or conservative nonoverlapping authenticated
bounds sufficient to establish every window condition.

10.2.8. The completed outer REVEAL may be formed after T_h.
Its forced successor cannot be finalized before the pulse.

### 10.3. First-attempt accounting

10.3.1. Exactly one hardware attempt per height is eligible
for the primary claim.

10.3.2. The first actual designated submission in the authorized
scope is the eligible attempt, including a submission that
later fails, times out or returns unusable evidence.

10.3.3. No eligible submission in the window is NO_ATTEMPT.

10.3.4. A second or later submission cannot replace the first
attempt for the primary result.

10.3.5. Publish all additional and accidental submissions and
classify them as ineligible.

10.3.6. Freeze the audit scope and the procedure associating
submissions with experiment, height, circuit and result slot.

10.3.7. Establish completeness independently through provider
logs or an approved independent audit.

10.3.8. Concealed jobs, deliberate substitution or inability
to establish complete attempt accounting prevents clearance.

10.3.9. A local receipt set establishes only uniqueness of the
receipt strings admitted to that history. It does not establish
complete provider submission history.

### 10.4. Attempt commitment

10.4.1. Before release T_h commit the completed eligible
measurement artifact in the authoritative public log.

10.4.2. Compute:

    attempt_digest =
        H(P_ATTEMPT6,exact_published_attempt_artifact_bytes)

10.4.3. The approved attempt profile must encode and bind:

- Registration hash.
- Height and input basis.
- Designated logical circuit identity and bytes or digest.
- Provider backend, job identity and result-slot identity.
- Measurement configuration and shot count.
- Raw provider result.
- Canonical sixteen-bin counts and bit-order mapping.
- Executed circuit and calibration commitments.
- Submission and completion evidence.
- Integer statistics and recomputed numerical verdict.

10.4.4. The frozen policy must specify exact attempt encoding,
provider decoding and all corresponding consistency checks.

10.4.5. Hash the original attempt artifact bytes. No implicit
normalization of raw provider evidence is permitted.

10.4.6. An authenticated log event must establish commitment
before T_h. A producer timestamp is insufficient.

10.4.7. Eventually disclosed measurement evidence must reproduce
the commitment and corresponding original Record fields.

10.4.8. The forced successor and its root are legitimately
finalized after T_h. The embedded parent must agree with the
authoritative admitted history.

### 10.5. Closing rule

10.5.1. Where a canonical scheduled pulse exists, publish REVEAL
if and only if the eligible first attempt is timely,
independently authenticated, numerically passing and compliant
with all applicable core and registered evidence requirements.

10.5.2. Otherwise publish FAIL with reason zero where ordinary
failure applies and registered integrity permits closure.

10.5.3. Selectively replacing a timely eligible passing result
with FAIL is a registered-policy violation.

10.5.4. A missing or insufficiently authenticated pulse prevents
either core closure.

10.5.5. Publish every authoritative closure no later than
24 hours after actual authenticated selecting-pulse release.

10.5.6. Nominal beacon cadence is not a substitute for the
authenticated release event.

10.5.7. Eventual successful closure does not erase a missed
registered deadline.

10.5.8. The frozen policy MUST identify how compliance findings
are attached to canonical records. An invalid registered
history may remain inspectable as a core history without a
registered clearance claim.

### 10.6. Failure classification

10.6.1. Record every established failure fact. For ordinary
nonqualifying evidence use this primary precedence.

| Priority | Classification | Meaning |
|---:|---|---|
| 1 | NO_ATTEMPT | No eligible first submission |
| 2 | PROVIDER_ERROR | Terminal failure without eligible measurement |
| 3 | INCOMPLETE_OR_LATE | Completion or commitment misses window |
| 4 | EVIDENCE_NOT_ELIGIBLE | Timely result lacks required authentication or linkage |
| 5 | NUMERICAL_FAIL | Otherwise eligible result fails numerical acceptance |

10.6.2. Separately classify registration-level and operational
failures:

- REGISTRATION_INVALID.
- BEACON_AUTH_FAILURE.
- BEACON_CONFLICT.
- BEACON_MISSING.
- ATTEMPT_ACCOUNTING_INVALID.
- CANONICAL_LOG_VIOLATION.
- CORE_ADMISSION_FAILURE.
- CLOSURE_LATE_OR_MISSING.

10.6.3. A registration-level failure cannot be concealed as
one of the permitted ordinary FAIL records.

10.6.4. Missingness and failure classifications authorize no
new selecting indices.

### 10.7. Primary pass predicate

10.7.1. Registration A PASS requires all of the following.

1. Exact prospectively admitted Registration.
2. All pre-hardware freeze and adversarial gates passed.
3. Twenty consecutive admitted authoritative closures.
4. At least eighteen admitted REVEALs.
5. Every REVEAL authenticated as timely eligible first-attempt
   hardware evidence.
6. Every FAIL consistent with the registered closing rule.
7. No substituted, missing or unresolved conflicting required
   beacon pulse.
8. Every closure deadline met.
9. Complete independently auditable attempt accounting.
10. Independent replay agreement and no unresolved integrity
    violation.

10.7.2. The numerical core is:

    admitted == 20
    verified >= 18
    unverified == 20-verified

10.7.3. No aggregate count can rescue an individually invalid
REVEAL or failed external gate.

10.7.4. Report FAIL for an established threshold or protocol
failure of the completed experiment.

10.7.5. Report INCOMPLETE for an unfinished experiment whose
outcome cannot yet be fully determined.

10.7.6. Report NOT CLEARED when necessary independent evidence
or integrity checks remain unresolved.

10.7.7. When more than one adverse condition applies, retain
every gate result and reason. No adverse condition becomes PASS
through status-label precedence.

10.7.8. Report the observed status at the registered reporting
deadline without replacing the experiment.

### 10.8. Publication package

10.8.1. Publish an immutable result package containing the
original Registration and hash, experiment identity, Genesis,
Manifest, model, descriptor, policy, approvals, anchor evidence,
publication proof, first release proof and census reference.

10.8.2. For every height include selecting index, authenticated
pulse and release evidence, input and successor bases, reference
row, admission state, verification flag, roots and failure
classification.

10.8.3. For every submitted job include provider, backend,
receipt, circuit and result slot, submission and terminal
status, shot configuration, logical and executed circuits,
transpilation, qubit mapping, execution settings, calibration,
raw results where available, normalized counts, bit-order
mapping, recomputed statistics, timing evidence, commitment,
eligibility, provenance and failure classification.

10.8.4. Identify independently retained restricted evidence and
its limitations on public reproduction. Do not publish private
API credentials or account secrets.

10.8.5. Publish every original outer record, embedded Record,
required Sidecar, inner and outer tip, physical basis,
verification flag, counter and used-receipt set.

10.8.6. Publish reference and independent verifier versions,
exact commands, replay outputs, rejections and mismatches.

10.8.7. Report at minimum:

- Horizon and admitted heights.
- VERIFIED, UNVERIFIED and nonadmitted heights.
- Eligible first attempts and completed first attempts.
- Passing eligible attempts.
- Total submitted jobs.
- Successful and failed executions.
- Additional and ineligible jobs.
- Failure and missingness counts.
- Hardware acceptance among completed eligible attempts.
- Passing eligible attempts divided by twenty.
- VERIFIED heights divided by twenty.
- Full physical transition distributions by applicable input.
- VERIFIED-subset transition distributions.
- Every primary gate and final status.

10.8.8. Disclose all observed counts even when the experiment
fails or remains incomplete.

10.8.9. A successful result establishes the specified operational
integration milestone only. It does not establish quantum
advantage, measurement-driven successors, scalable performance,
universal device reliability or the nature of reality.

### 10.9. Withdrawal criteria

10.9.1. Withdraw the operational milestone if the horizon or
verified threshold is unmet.

10.9.2. Withdraw hardware provenance or timing claims lacking
the required independent evidence.

10.9.3. Withdraw the affected physical-integrity claim if valid
histories with common required inputs yield different physical
bases at a shared height.

10.9.4. Withdraw canonical replay claims if invalid original
bytes can be silently ignored, repaired or normalized.

10.9.5. Withdraw prospective claims when registration ordering
cannot be verified.

10.9.6. Withdraw independent replay agreement if implementations
disagree on accepted bytes, commitments, bases, flags,
identifiers or receipt consumption.

10.9.7. Withdraw Registration A clearance if first-attempt
completeness, authoritative history or measurement-window
compliance cannot be established.

## 11. Golden artifacts and independent verification

### 11.1. Core golden JSON

11.1.1. Preserve:

    experiments/qblock_chain5_golden.py
    experiments/golden/qblock_chain5_golden.json

11.1.2. The pinned historical file is an unregistered core
fixture with start_pulse 1000 and stride 1.

11.1.3. Require the following top-level field interpretations.

| JSON field | Meaning |
|---|---|
| contract | Historical format description |
| note | Informational fixture description |
| genesis | Original Genesis hex |
| manifest | Original Manifest hex |
| start_pulse | U64 |
| stride | Positive U64 |
| start_chain_tip | Expected initial outer digest hex |
| pulses | Object mapping decimal indices to 64-byte hex |
| pulses_missing_from | First unavailable fixture index |
| blocks | Ordered accepted block objects |
| accepted_alternatives_after_block_1 | Two branching control inputs |
| rejects_apply_after_block | Accepted prefix length for negatives |
| rejected | Named negative inputs and expected identifiers |
| successor_vectors | Direct selector examples |
| final_basis | Expected final physical basis |
| final_quantum_height | Expected final height |
| verified_blocks | Final verified count |
| unverified_blocks | Final unverified count |
| trajectory | Ordered height/basis/Boolean triples |

11.1.4. Parse genesis and manifest directly using sections
3.4 and 3.5. Do not generate replacement demonstration objects.

11.1.5. For an index at or above pulses_missing_from, or an
absent map key, the synthetic lookup reports missingness.
Otherwise decode the listed value.

11.1.6. Decode each blocks entry using the following fields.

| Field | Meaning |
|---|---|
| record | Exact outer record hex |
| kind | Expected REVEAL or FAIL |
| sidecars | Null or three-artifact object |
| basis_after | Expected resulting basis |
| chain_tip_after | Expected outer hash |
| quantum_tip_after | Expected inner hash |
| verified | Expected Boolean |

11.1.7. The sidecars object has exactly logical, executed and
calibration hexadecimal strings. Decode to immutable bytes.

11.1.8. Determine kind and verification status from the actual
outer bytes. Compare with the supplied expectations.

11.1.9. Decode and admit all six original records in order.
Require four REVEALs and two FAILs.

11.1.10. Expected historical trajectory:

| Height | Basis | VERIFIED |
|---:|---:|---|
| 1 | 9 | true |
| 2 | 3 | true |
| 3 | 3 | false |
| 4 | 5 | true |
| 5 | 12 | false |
| 6 | 12 | true |

11.1.11. Expected initial Genesis hash:

    ff15087d4f15e6ae0a235be1ea363ed7db4b2283f0d340d0a803343042d6a4d1

11.1.12. Expected Manifest hash:

    c35b241d0e1f2b3d89e5d93e9e7b28efa1c499a942e155770bec6822a5e0da8e

11.1.13. Expected initial outer tip:

    3341ba5f4f64562a3c32a3ee35080de7c873694c0f8a1614dda1463f2bfe7b56

11.1.14. Expected final outer tip:

    eb33f047d59b0d2e288c71d708da65dfe4d5da91b797cd0a364e0eb35cefdc06

11.1.15. Compare both tips and physical basis after each block,
and compare final counters, height and complete trajectory.

11.1.16. Maintain the full used-receipt set even when a
historical file does not explicitly store the expected set.

11.1.17. For the rejection fixture restore the exact state
after rejects_apply_after_block accepted entries. The pinned
file specifies one.

11.1.18. Each rejected entry contains name, record, sidecars
and rule. Independently admit the supplied bytes against a
fresh copy of that prefix.

11.1.19. Compare the independently computed rejection identifier
to rule. The expected rule must never determine the result.

11.1.20. Require the complete accepted state to remain unchanged
after every rejection.

11.1.21. The historical file contains thirty rejection cases
spanning fourteen public byte-path identifiers.

11.1.22. The accepted_alternatives_after_block_1 object contains
fail and reveal hexadecimal outer records and sidecars for
the REVEAL. Admit each independently from the same prefix.

11.1.23. Require both alternatives to advance, agree on physical
basis, preserve the correct previous receipt set and differ
appropriately in verification accounting.

11.1.24. Each successor_vectors object contains pulse_index,
basis, height and successor. Resolve the listed fixture pulse,
execute section 4.3 and compare to successor.

11.1.25. Direct selector examples are independent of schedule
admission. They include MAX64 as an exact integer.

11.1.26. The historical set has seventy-two examples formed from
four pulse indices, six bases and three heights.

11.1.27. An implementation that cannot compute a required
decision MUST report NOT COVERED. It cannot report an expected
answer as a successful independent decision.

### 11.2. Expanded golden obligations

11.2.1. Preserve historical artifacts and produce separately
versioned strict-registration and authenticated-beacon fixtures.

11.2.2. A complete registration fixture must supply original
QRG6 bytes and hash, descriptor, policy, Genesis, Manifest,
authentication evidence, publication evidence, independently
defined registry state and qualification decisions.

11.2.3. Include exact hash domains, original evidence, both
tips, bases, flags, counters and consumed-receipt sets at
every admitted height.

11.2.4. The BND1 cross-language package must include exact
descriptor bytes, key, certificate DER, raw pulse objects,
signed messages or their hashes, canonical outputs,
predecessor and precommitment relationships and all negative
expectations.

11.2.5. Include at least twenty named core rejection cases and
every mandatory conformance vector, with separate deterministic
fixture artifacts permitted.

11.2.6. A deterministic generator must reproduce each frozen
project-generated artifact byte for byte.

11.2.7. Regeneration using the reference implementation does
not establish independent verification.

11.2.8. An independent implementation must reproduce all
mandatory bytes, hashes, acceptance decisions, rejection
identifiers, states, registration decisions and applicable
provenance classifications.

11.2.9. A checker that only compares supplied expected
fingerprints without semantic admission is partial.

## 12. Behavioral and experimental gates

### 12.1. Fixtures

12.1.1. The common core conformance fixture uses start_pulse
100, stride 5, vacuum 5 and selecting indices 105,110,115.

12.1.2. Its synthetic pulse function is BLAKE2b-512 of LE64(i)
with personalization conf-fixture, standard unkeyed sequential
parameters and 64-byte digest size.

12.1.3. The historical golden schedule in section 11 remains
a distinct fixture.

12.1.4. The strict synthetic registration fixture uses
horizon 6, anchor_index 95 and authenticated test ordering:

    anchor release < public registration < pulse 105 release

12.1.5. Clearly identify test-only keys, timestamps, synthetic
provider results and simulated registries.

12.1.6. Each independent mutation begins with a suitable valid
fixture. A compound mutation must explicitly identify every
fault introduced and the expected precedence.

12.1.7. Every substantive negative test must check the expected
identifier and the preceding complete state.

### 12.2. Behavioral mutation gate

12.2.1. Provide at least forty-five genuine behavioral tests
plus the complete expanded vector set.

12.2.2. Count a test only when it would fail under an
appropriately incorrect implementation of its intended property.

12.2.3. Test-count assertions, unconditional successes and
tautologies do not count.

12.2.4. Directly mutate every constrained outer field and
cover every constrained inherited Record field through direct
or documented adapter-level regression tests.

12.2.5. Exercise commitment sensitivity using independently
valid alternate evidence.

12.2.6. Provide at least thirty source mutants augmented by the
following mandatory semantic mutations.

| ID | Required mutation |
|---|---|
| M01 | Delete original successor-root check |
| M02 | Reconstruct rather than hash the original record |
| M03 | Introduce a second beacon lookup |
| M04 | Ignore FAIL Sidecars |
| M05 | Clear used receipts on FAIL |
| M06 | Skip embedded parent validation |
| M07 | Skip embedded height validation |
| M08 | Move receipt reuse behind inherited verification |
| M09 | Treat authenticated conflict as missing |
| M10 | Remove exact beacon-value type validation |
| M11 | Remove schedule-overflow precondition |
| M12 | Remove registered horizon enforcement |
| M13 | Remove anchor equality |
| M14 | Remove prospective-publication verification |
| M15 | Remove registration identity uniqueness |
| M16 | Substitute the registered descriptor |
| M17 | Permit a second eligible attempt |
| M18 | Ignore late preselection commitment |
| M19 | Exclude a failed height from the denominator |
| M20 | Change compound rejection precedence |
| M21 | Remove immutable Manifest snapshot |
| M22 | Permit a mutable registration substitute |
| M23 | Remove Sidecar member-type validation |
| M24 | Allow one forbidden first withholding submission |
| M25 | Stop previous-block grinding after its first candidate |

12.2.7. Assert each source replacement occurs exactly once
before evaluating it.

12.2.8. Run the unchanged copied source with the same test,
selection and environment before evaluating each mutant.

12.2.9. Require the intended named behavioral assertion or
expected behavioral discrepancy to detect the mutant.

12.2.10. An import failure, setup exception, missing dependency
or unrelated failure is not a successful mutation kill.

12.2.11. Publish a matrix with the changed rule, named test,
unchanged result, mutant result and evidence of intended failure.

### 12.3. Producer-steering experiments

12.3.1. Preserve earlier experiment artifacts including:

    experiments/qblock_steer_v5.py
    runs/2026-12-15_qblock_steer_v5.json
    experiments/qblock_steer_v6.py
    runs/2026-12-16_qblock_steer_v6.json

12.3.2. Publish corrected results as new versioned artifacts.

12.3.3. Run at least 200 paired trials per condition.

12.3.4. Use the non-vacuum neutral basis with reference
probability closest to 0.25 under the vacuum row. Break equal
distances by smaller basis. The resulting target is 6.

12.3.5. Within each comparison hold Genesis, model, schedule
and canonical pulse values fixed.

12.3.6. Exercise the following conditions through actual
byte admission.

| Condition | Required exercise |
|---|---|
| Backdate | Submit otherwise valid alternative-index records |
| Presign | Admit sixteen distinct candidates independently from the same parent |
| Withhold | Exercise sixteen distinct publication or selecting opportunities and retain incomplete states |
| Abort/retry | Construct ten alternative closures and attempt repeated closure of the original settled height |
| Histogram shaping | Admit at least eight distinct passing histograms with different target counts |
| Previous-block grinding | Admit sixty-four distinct previous records and actual subsequent records on each eligible branch |
| REVEAL versus FAIL | Independently admit both kinds on paired alternative histories |

12.3.7. A forbidden index acceptance must fail the experiment,
including acceptance of the first submitted candidate.

12.3.8. Branch comparisons must retain the same parent state.
Reusing an already advanced state does not test alternative
valid branches.

12.3.9. Previous-block grinding must use distinct original
records and eligible job identities. Do not terminate after
the first successful candidate.

12.3.10. Compare the actual admitted bases at every shared
height of each branch against its paired honest history.

12.3.11. Do not return an honest basis as a replacement for
an attacker's missing, rejected or withheld state.

12.3.12. Require exact paired equality. Aggregate zero gain
cannot compensate for any unequal corresponding admitted bases.

12.3.13. Publish trial counts, target, baseline and attacked
shares, gain, candidate counts, admitted counts, rejection
identifiers, per-trial per-height bases and all withheld or
incomplete branches.

12.3.14. Label independently reconstructed scheduled states
separately from actual admitted states.

12.3.15. Different evidence commitments with identical physical
bases are expected.

### 12.4. Selective-verification diagnostic

12.4.1. Use the same scheduled physical trajectory as the paired
baseline.

12.4.2. In the explicitly adversarial synthetic condition,
admit a valid REVEAL only when the forced successor is the
target and admit FAIL elsewhere.

12.4.3. Compute from actual accepted records:

    full_target_share = target_outcomes / admitted_blocks
    verified_fraction = verified_blocks / admitted_blocks
    verified_target_share =
        verified_target_outcomes / verified_blocks

12.4.4. Report undefined verified_target_share when the
denominator is zero.

12.4.5. Where at least one target is verified, require
verified_target_share = 1 in this condition.

12.4.6. Independently require attacked full_target_share to
equal baseline full_target_share.

12.4.7. Publish the selected-subset limitation and compare
the result with section 9.7.

12.4.8. Hardcoded zero counters or unexecuted placeholder
loops do not satisfy this diagnostic.

### 12.5. Schedule-grinding integration

12.5.1. Preserve:

    experiments/qblock_genesis_grind_v5.py
    runs/2026-12-16_qblock_genesis_grind_v5.json

12.5.2. Execute a corrected prospective-registration test
demonstrating that retrospective schedule selection can find
favorable schedules.

12.5.3. Submit those retrospectively selected registrations
to actual registration admission and require prospective
rejection.

12.5.4. Demonstrate that a prospectively fixed registration
remains eligible regardless of the resulting target outcome.

12.5.5. Retain abandoned and incomplete registrations in the
test census.

12.5.6. Synthetic blind selection demonstrates behavior under
the fixture assumptions. It does not establish real public
registration or real beacon unpredictability.

### 12.6. Tooling and release

12.6.1. The Python reference uses Python 3.11 or later and
approved dependencies.

12.6.2. Satisfy configured lint and strict type checking.

12.6.3. Preserve exact commands, versions and outputs for
behavioral, control, mutation, steering and independent tests.

12.6.4. Mark unavailable or unexecuted checks NOT RUN.

12.6.5. Execute every mandatory vector and behavioral gate before
hardware freeze.

12.6.6. Require independent agreement on the complete golden
state, negative decisions, registration and authenticated
beacon evidence.

12.6.7. Test each required hardware clearance gate individually
while retaining eighteen numerically passing REVEALs.
Every disabled gate must prevent PASS.

12.6.8. Registration A remains NOT FROZEN until all requirements
and experiment-specific freeze inputs are independently met.

## 13. Complete conformance vector register

13.1. The following tables are normative. An existing test
reference identifies relevant repository coverage at the
reviewed commit. It does not certify full v0.7 compliance.

13.2. MISSING means an exact qualifying test was not established
in the reviewed material. Partial or legacy tests are identified
where useful and do not count as completed strict coverage.

13.3. Test reference abbreviations:

| Prefix | File |
|---|---|
| V | tests/test_qblock_chain5_conformance.py |
| C | tests/test_qblock_chain5.py |
| T | tests/test_qblock_chain5_review.py |
| G | tests/test_qblock_chain5_golden.py |
| R | tests/test_qblock_registration.py |
| B | tests/test_qblock_beacon.py |
| H | tests/test_qblock_beacon_real_pulses.py |

13.4. V:NN denotes test_q5_NN_* in the named conformance file.
G:name denotes the named entry executed by
test_each_reject_gives_its_recorded_identifier.
Other abbreviated function names omit the test_ prefix.

13.5. A table entry naming an existing test does not waive
the complete-state, exact-precedence and independent-verifier
requirements.

13.6. For every negative vector require the specified rejection,
no unauthorized resolution and unchanged preceding admitted
state, as applicable.

### 13.7. Core conformance vectors

| ID | Input | Expected identifier or result | Existing test or MISSING |
|---|---|---|---|
| Q5-01 | Valid Genesis, start 100, stride 5 | ACCEPT, canonical first tip | V:01 |
| Q5-02 | Negative start | C5-SCHEDULE | V:02 |
| Q5-03 | Zero stride | C5-SCHEDULE | V:03 |
| Q5-04 | Oversized start | C5-SCHEDULE | V:04 |
| Q5-05 | Oversized stride | C5-SCHEDULE | V:05 |
| Q5-06 | Boolean schedule | C5-SCHEDULE | V:06 |
| Q5-07 | Wrong Manifest commitment | C5-GENESIS | C:reject_manifest_mismatch |
| Q5-08 | Wrong model commitment | C5-GENESIS | C:reject_model_mismatch |
| Q5-09 | Unknown outer magic | C5-KIND | V:09 |
| Q5-10 | Historical COMMIT | C5-KIND | G:chain-4-commit-magic |
| Q5-11 | REVEAL version 2 | C5-FORMAT | V:11 |
| Q5-12 | FAIL version 2 | C5-FORMAT | V:12 |
| Q5-13 | Truncated REVEAL | C5-FORMAT | G:reveal-truncated |
| Q5-14 | Truncated FAIL | C5-FORMAT | G:fail-truncated |
| Q5-15 | REVEAL trailing byte | C5-FORMAT | V:15 |
| Q5-16 | FAIL trailing byte | C5-FORMAT | G:fail-trailing-byte |
| Q5-17 | Wrong REVEAL parent | C5-PARENT | G:reveal-wrong-prev-head |
| Q5-18 | Wrong FAIL parent | C5-PARENT | G:fail-wrong-prev-head |
| Q5-19 | Repeated outer height | C5-HEIGHT | G:fail-repeated-height |
| Q5-20 | Skipped outer height | C5-HEIGHT | G:fail-skipped-height |
| Q5-21 | Next-height or selecting-index overflow | C5-OVERFLOW, no lookup | V:21 index case, height case MISSING |
| Q5-22 | Height one REVEAL selects 106 | C5-SELECT-INDEX | V:22 |
| Q5-23 | Height one FAIL selects 104 | C5-SELECT-INDEX | V:23 |
| Q5-24 | Missing REVEAL pulse | C5-PULSE-MISSING | V:24 |
| Q5-25 | Missing FAIL pulse | C5-PULSE-MISSING | V:25 |
| Q5-26 | 63-byte returned pulse | C5-BEACON-FORMAT | V:26 |
| Q5-27 | 65-byte returned pulse | C5-BEACON-FORMAT | T:beacon_value_must_be_64_immutable_bytes |
| Q5-28 | Altered REVEAL pulse | C5-BEACON-MISMATCH | G:reveal-neighbour-pulse |
| Q5-29 | Altered FAIL pulse | C5-BEACON-MISMATCH | G:fail-zero-pulse |
| Q5-30 | Malformed embedded Record | C5-RECORD | G:reveal-embedded-magic |
| Q5-31 | Wrong embedded height | C5-HEIGHT | G:reveal-embedded-height |
| Q5-32 | Wrong embedded parent | C5-PARENT | G:reveal-embedded-parent |
| Q5-33 | REVEAL without Sidecars | C5-SIDECAR | G:reveal-without-sidecars |
| Q5-34 | FAIL with Sidecars | C5-SIDECAR | G:fail-with-sidecars |
| Q5-35 | Exact reused receipt | C5-JOB-REUSED | T:reused_receipt_is_job_reused_even_after_a_fail |
| Q5-36 | Nonpassing decoded histogram | C5-ACCEPTANCE | G:reveal-failing-histogram |
| Q5-37 | Passing histogram, verdict zero | C5-VERDICT | G:reveal-verdict-0-on-passing-histogram |
| Q5-38 | Wrong REVEAL successor | C5-SUCCESSOR | G:reveal-other-successor |
| Q5-39 | Wrong FAIL successor | C5-SUCCESSOR | G:fail-other-successor |
| Q5-40 | Correct basis, wrong original successor root | C5-SUCCESSOR-ROOT | G:reveal-zero-successor-root |
| Q5-41 | Wrong embedded input basis | C5-QUANTUM | MISSING |
| Q5-42 | Wrong parent state root | C5-QUANTUM | MISSING |
| Q5-43 | Wrong embedded model digest | C5-QUANTUM | MISSING |
| Q5-44 | Wrong embedded Manifest digest | C5-QUANTUM | MISSING |
| Q5-45 | Unregistered circuit index | C5-QUANTUM | MISSING |
| Q5-46 | Incorrect Sidecar contents | C5-QUANTUM | G:reveal-wrong-calibration-sidecar |
| Q5-47 | Incorrect stored statistic with passing counts | C5-QUANTUM | G:reveal-wrong-shot-count-field, remaining statistics MISSING |
| Q5-48 | Wrong reference denominator | C5-QUANTUM | MISSING |
| Q5-49 | Valid REVEAL | ACCEPT, verified increment | G:the_good_records_the_rejects_were_cut_from_are_accepted |
| Q5-50 | Valid FAIL | ACCEPT, unverified increment | V:50 |
| Q5-51 | Paired REVEAL and FAIL | Equal physical basis | C:reveal_and_fail_same_basis |
| Q5-52 | Append identical accepted bytes twice | C5-HEIGHT | MISSING |
| Q5-53 | Valid alternate unused job | ACCEPT, different commitment | MISSING, C:job_label_does_not_affect_successor checks basis |
| Q5-54 | Alternate U32 FAIL reason | ACCEPT, different commitment | T:any_32_bit_reason_is_admitted_and_changes_only_the_evidence |
| Q5-55 | Alternate consistent passing histogram | ACCEPT, same successor | MISSING |
| Q5-56 | Authenticated pulse conflict | C5-BEACON-CONFLICT | B:chain5_mapping |
| Q5-57 | REVEAL magic and kind 2 | C5-FORMAT | G:reveal-kind-byte-2 |
| Q5-58 | FAIL magic and kind 1 | C5-FORMAT | G:fail-kind-byte-1 |
| Q5-59 | REVEAL with explicit kind deleted | C5-FORMAT | MISSING |
| Q5-60 | FAIL with explicit kind deleted | C5-FORMAT | MISSING |
| Q5-61 | Boolean typed FAIL height | C5-FORMAT | T:typed_fail_refuses_booleans_and_out_of_range |
| Q5-62 | Noninteger typed selecting index | C5-FORMAT | T:typed_fail_refuses_booleans_and_out_of_range, Boolean case |
| Q5-63 | Negative typed DTO reason | C5-FORMAT | T:typed_fail_refuses_booleans_and_out_of_range |
| Q5-64 | Oversized typed DTO reason | C5-FORMAT | T:typed_fail_refuses_booleans_and_out_of_range |
| Q5-65 | Noninteger or Boolean selector basis | C5-QUANTUM | MISSING |
| Q5-66 | Eight-byte direct selector pulse | C5-BEACON-FORMAT | T:forced_successor_refuses_bad_inputs |
| Q5-67 | Oversized direct selector height | C5-HEIGHT, no hash | T:forced_successor_refuses_bad_inputs, hash assertion MISSING |
| Q5-68 | 64-character text returned as pulse | C5-BEACON-FORMAT | T:beacon_value_must_be_64_immutable_bytes |
| Q5-69 | Pulse authentication failure | C5-BEACON-AUTH | B:chain5_mapping |
| Q5-70 | Unexpected adapter malfunction | C5-BEACON-ERROR | T:beacon_outcomes_are_not_collapsed_into_missing |
| Q5-71 | Changing FAIL lookup | One lookup, original commitment | T:fail_bytes_one_lookup_and_original_bytes_committed |
| Q5-72 | Changing REVEAL lookup | One lookup, original commitment | T:reveal_bytes_one_lookup_and_original_bytes_committed |
| Q5-73 | Different valid pulses producing same basis | Different original commitments | MISSING |
| Q5-74 | REVEAL after FAIL with FAIL parent | ACCEPT | C:reveal_after_fail |
| Q5-75 | REVEAL after FAIL uses previous REVEAL parent | C5-PARENT | MISSING |
| Q5-76 | Exact receipt reused after FAIL | C5-JOB-REUSED | T:reused_receipt_is_job_reused_even_after_a_fail |
| Q5-77 | FAIL with accumulated receipts | Preserve exact used set | T:reused_receipt_is_job_reused_even_after_a_fail |
| Q5-78 | Wrong outer parent and index | C5-PARENT | T:wrong_parent_wins_over_wrong_select_index |
| Q5-79 | Wrong outer parent and missing pulse | C5-PARENT | T:wrong_parent_wins_over_missing_pulse |
| Q5-80 | Reused receipt and wrong verdict | C5-JOB-REUSED | MISSING |
| Q5-81 | Wrong verdict and wrong successor | C5-VERDICT | MISSING |
| Q5-82 | Forced successor has zero measured count | ACCEPT when otherwise passing | MISSING |
| Q5-83 | Supported mutation of admitted schedule | Rejected or impossible | T:admitted_state_cannot_be_edited |
| Q5-84 | Start MAX64, stride 1, first advance | C5-OVERFLOW, no lookup | MISSING, V:21 uses stride 2 |
| Q5-85 | Different accepted original evidence | Different original commitments | T:any_32_bit_reason_is_admitted_and_changes_only_the_evidence |

### 13.8. Registration and hardware vectors

| ID | Input | Expected identifier or result | Existing test or MISSING |
|---|---|---|---|
| Q6-01 | Valid prospective synthetic QRG6 | ACCEPT | MISSING |
| Q6-02 | Wrong registration length | C6-REG-FORMAT | MISSING |
| Q6-03 | Unsupported registration version | C6-REG-FORMAT | MISSING |
| Q6-04 | Registration trailing byte | C6-REG-FORMAT | MISSING |
| Q6-05 | All-zero experiment identity | C6-REG-ID | MISSING, R covers legacy |
| Q6-06 | Different valid Genesis | C6-REG-GENESIS | MISSING |
| Q6-07 | Encoded zero horizon | C6-REG-SCHEDULE | MISSING |
| Q6-08 | Encoded zero stride | C6-REG-SCHEDULE | MISSING |
| Q6-09 | Final selecting overflow | C6-REG-SCHEDULE, no lookup | MISSING, R:horizon_does_not_fit_rejected is legacy |
| Q6-10 | First selecting overflow | C6-REG-SCHEDULE | MISSING |
| Q6-11 | Altered descriptor | C6-REG-BEACON | MISSING |
| Q6-12 | Unapproved beacon trust root | C6-REG-BEACON | MISSING |
| Q6-13 | Altered policy bytes | C6-REG-POLICY | MISSING |
| Q6-14 | Matching digest, unsupported policy | C6-REG-POLICY | MISSING |
| Q6-15 | Anchor equal to first selecting index | C6-REG-ANCHOR | MISSING |
| Q6-16 | Anchor above first selecting index | C6-REG-ANCHOR | MISSING |
| Q6-17 | Incorrect anchor output | C6-REG-ANCHOR | MISSING |
| Q6-18 | Unauthenticated designated anchor | C6-REG-ANCHOR | MISSING |
| Q6-19 | Historical anchor without publication proof | C6-REG-PUBLICATION or provisional | MISSING |
| Q6-20 | Self-declared Git time alone | C6-REG-PUBLICATION | MISSING |
| Q6-21 | Publication after first pulse | C6-REG-PROSPECTIVE | MISSING |
| Q6-22 | Publication exactly at first pulse | C6-REG-PROSPECTIVE | MISSING |
| Q6-23 | Overlapping publication and first-release bounds | C6-REG-PROSPECTIVE | MISSING |
| Q6-24 | Authentic prospective ordering | ACCEPT | MISSING |
| Q6-25 | Identical registration delivery | Idempotent | MISSING, R has legacy book |
| Q6-26 | Conflicting registration for same ID | C6-REG-DUPLICATE | MISSING |
| Q6-27 | New ID after unfavorable result | Retain earlier census entry | MISSING |
| Q6-28 | Same legacy start tip, different registered beacons | Different qualified pairs | MISSING |
| Q6-29 | Schedule override during registered replay | C5-SCHEDULE | MISSING |
| Q6-30 | Registered horizon plus one | C6-HORIZON | MISSING |
| Q6-31 | Registration submitted as advancement | C5-KIND | MISSING |
| Q6-32 | No production beacon authentication | Clearance denied | MISSING |
| Q6-33 | Eligible preselection evidence commitment | Timing gate passes | MISSING |
| Q6-34 | Commitment after selecting pulse | Ineligible | MISSING |
| Q6-35 | Failed first attempt, passing retry | Retry ineligible | MISSING |
| Q6-36 | No attempt, available canonical pulse | Ordinary FAIL | MISSING |
| Q6-37 | Missing scheduled pulse | No closure | MISSING |
| Q6-38 | Eligible PASS selectively replaced by FAIL | Policy violation | MISSING |
| Q6-39 | Twenty closures, eighteen qualifying REVEALs, all gates | PASS | MISSING |
| Q6-40 | Twenty closures, seventeen qualifying REVEALs | FAIL | MISSING |
| Q6-41 | Nineteen closures, nineteen REVEALs | INCOMPLETE while unfinished | MISSING |
| Q6-42 | Eighteen numerical passes without provenance | NOT CLEARED | MISSING |
| Q6-43 | Eighteen passes including ineligible retry | FAIL or NOT CLEARED according to evidence | MISSING |
| Q6-44 | Omitted failed job | Accounting gate fails | MISSING |
| Q6-45 | Supersede unfavorable registration | Preserve original registration | MISSING |
| Q6-46 | Different valid registrations, same physical inputs | Different registration hashes, same path | MISSING |
| Q6-47 | Hardware Manifest missing designated circuit | C6-REG-POLICY | MISSING |
| Q6-48 | Hardware Manifest wrong shots | C6-REG-POLICY | MISSING |
| Q6-49 | Nonzero FAIL reason under Registration A | C5-REASON | MISSING |
| Q6-50 | Eventual closure after deadline | Milestone denied | MISSING |
| Q6-51 | Synthetic callback presented as authenticated beacon | Clearance denied | MISSING |
| Q6-52 | Anchor release after claimed registration publication | C6-REG-PROSPECTIVE | MISSING |
| Q6-53 | Two core histories, one authoritative log | Only authoritative history qualifies | MISSING |
| Q6-54 | Omitted abandoned registration | Census incomplete | MISSING |
| Q6-55 | Claimed timely result without timing proof | Timing clearance denied | MISSING |
| Q6-56 | Attempt label matches, authenticated counts differ | Provenance or consistency gate fails | MISSING |

### 13.9. Authenticated beacon vectors

| ID | Input | Expected identifier or result | Existing test or MISSING |
|---|---|---|---|
| B01 | Descriptor roundtrip and trailing data | Exact roundtrip, BeaconAuthError on trailing data | B:descriptor_and_signature |
| B02 | Valid strict RSA signature | true | B:descriptor_and_signature |
| B03 | Wrong signed message | false | B:descriptor_and_signature |
| B04 | Signature integer at modulus | false | B:descriptor_and_signature |
| B05 | Wrong signature length | false | B:descriptor_and_signature |
| B06 | Valid consecutive signed pulses | ACCEPT | B:valid_and_immutable |
| B07 | Reordered array and identical duplicate | Idempotent | B:valid_and_immutable |
| B08 | Missing scheduled pulse | PulseMissing | B:valid_and_immutable |
| B09 | Missing intermediate pulse | PulseMissing for suffix | B:missing_gap |
| B10 | Missing first pulse | No usable prefix | B:missing_first |
| B11 | Changed output | BeaconAuthError | B:tampered_output |
| B12 | Changed signed field | BeaconAuthError | B:tampered_signed_field |
| B13 | Two valid differing outputs | BeaconConflict | B:signed_conflict |
| B14 | Unauthenticated competing value | BeaconAuthError | B:unsigned_conflict_is_auth_failure |
| B15 | Signed wrong predecessor | BeaconAuthError | B:signed_bad_previous |
| B16 | Signed wrong precommitment | BeaconAuthError | B:signed_bad_precommit |
| B17 | Wrong boundary skip reference | BeaconAuthError | B:signed_bad_skip_boundary |
| B18 | Signed abnormal status | BeaconAuthError | B:signed_bad_status |
| B19 | Descriptor or certificate substituted | BeaconAuthError | B:wrong_descriptor_or_certificate |
| B20 | Duplicate JSON key | BeaconAuthError | B:duplicate_json_keys |
| B21 | Boolean pulse index | BeaconAuthError | B:bad_types |
| B22 | Missing archive | Operational error | B:missing_file_operational |
| B23 | Invalid signature with recomputed output | BeaconAuthError | B:rehashed_forgery |
| B24 | Adapter mapped into chain admission | Exact C5 outcomes | B:chain5_mapping |
| B25 | Delete source file after verified load | Identical immutable lookup | B:valid_and_immutable |
| B26 | Twenty historical NIST pulses | All valid | H:all_twenty_real_pulses_verify |
| B27 | Certificate fingerprint compared with historical pulse identities | Exact equality | H:certificate_is_the_one_the_pulses_name |
| B28 | Changed historical signed fields | BeaconAuthError | H:a_changed_field_is_refused |
| B29 | Wrong historical RSA key | BeaconAuthError | H:a_wrong_key_is_refused |
| B30 | Historical evidence gap | PulseMissing | H:a_gap_in_the_evidence_is_a_missing_pulse |
| B31 | Later observer supplies authenticated conflict | Durable suspension | MISSING |
| B32 | Retry older clean snapshot after conflict | Suspension retained | MISSING |
| B33 | Production registration with unapproved descriptor binding | C6-REG-BEACON | MISSING |

### 13.10. v0.7 regression and integration vectors

| ID | Input | Expected identifier or result | Existing test or MISSING |
|---|---|---|---|
| Q7-01 | Edit caller-owned Manifest list after start | Committed snapshot unchanged | T:manifest_changed_by_the_caller_after_start_changes_nothing |
| Q7-02 | Boolean or malformed Manifest entry | C5-GENESIS | T:malformed_manifest_is_genesis |
| Q7-03 | Wrong-width or mutable Genesis member | C5-GENESIS | T:malformed_genesis_is_genesis |
| Q7-04 | Text or mutable Sidecar member | C5-SIDECAR | T:sidecar_members_are_exact_bytes |
| Q7-05 | Malformed Sidecar and wrong verdict | C5-SIDECAR | T:malformed_sidecar_wins_over_a_wrong_verdict |
| Q7-06 | Malformed Sidecar and malformed embedded encoding | C5-SIDECAR | MISSING |
| Q7-07 | Empty typed REVEAL input | C5-FORMAT, zero lookup | MISSING, T currently expects C5-RECORD |
| Q7-08 | Correct-width malformed embedded input | C5-RECORD | T:malformed_embedded_record_is_record |
| Q7-09 | Invalid typed FAIL reason | C5-REASON, zero lookup | C:reject_reason_nonzero, lookup assertion MISSING |
| Q7-10 | Invalid typed REVEAL at horizon | C5-FORMAT | MISSING |
| Q7-11 | Invalid typed FAIL at horizon | C5-REASON | MISSING |
| Q7-12 | Empty outer bytes at horizon | C5-FORMAT | MISSING |
| Q7-13 | Wrong outer height at horizon | C5-HEIGHT | MISSING |
| Q7-14 | Valid next outer height past horizon | C6-HORIZON | MISSING |
| Q7-15 | Adapter raises IndexError | C5-BEACON-ERROR | T:beacon_outcomes_are_not_collapsed_into_missing |
| Q7-16 | Adapter raises generic LookupError | C5-BEACON-ERROR | MISSING |
| Q7-17 | Explicit PulseMissing or fixture KeyError | C5-PULSE-MISSING | T:beacon_outcomes_are_not_collapsed_into_missing |
| Q7-18 | Mutable substitute for typed Registration | C6-REG-FORMAT | MISSING |
| Q7-19 | Mutation of caller-held registration after opening | No horizon or policy change | MISSING |
| Q7-20 | Anchor lookup returns bytearray | C6-REG-ANCHOR | MISSING |
| Q7-21 | Anchor lookup returns None | C6-REG-ANCHOR | MISSING |
| Q7-22 | Malformed Genesis and invalid anchor | C5-GENESIS before lookup | MISSING |
| Q7-23 | Wrong Genesis commitment and invalid anchor | C6-REG-GENESIS before lookup | MISSING |
| Q7-24 | Final selecting index exactly MAX64 | ACCEPT when otherwise valid | MISSING |
| Q7-25 | Producer publication scalar alone | C6-REG-PUBLICATION | MISSING |
| Q7-26 | Typed REVEAL and byte-path admission | Full state agreement, one lookup each | T:typed_and_byte_paths_give_the_same_state, exact combined assertion MISSING |
| Q7-27 | Direct decoder of golden Genesis and Manifest | Independent canonical reconstruction | MISSING |
| Q7-28 | All thirty historical rejects in second language | All identifiers independently computed | MISSING |
| Q7-29 | Forged accepted block with recomputed tip | Semantic rejection | MISSING |
| Q7-30 | Changed measurement-chain tip expectation | Independent mismatch detected | MISSING |
| Q7-31 | First forbidden withholding candidate accepted | Steering experiment must fail | MISSING |
| Q7-32 | Sixteen valid independent presigned branches | Sixteen admitted, identical basis | MISSING |
| Q7-33 | Eight genuinely shaped passing branches | Eight admitted, identical basis | MISSING |
| Q7-34 | Sixty-four preceding histories and subsequent records | All branch pairs agree | MISSING |
| Q7-35 | Target-only verification with actual records | Full share unchanged, subset share one when defined | MISSING |
| Q7-36 | No verified records in diagnostic | Undefined subset share from actual counts | MISSING |
| Q7-37 | Retrospectively optimized schedules | C6-REG-PROSPECTIVE | MISSING |
| Q7-38 | Prospectively fixed unfavorable schedule | Remains eligible | MISSING |
| Q7-39 | Toggle each required gate with eighteen numerical passes | Every missing gate prevents PASS | MISSING |
| Q7-40 | Complete registered independent replay | Matching qualified identity and every state component | MISSING |
~~~~

# Part 3 — White-paper summary and changes

FILE: docs/whitepaper/QuantumBlock_v0.7_Summary.md

~~~~markdown
# How the quantum region advances

The simulation contains a small physical system with four sites.
At each step, it can move into one of six possible states.

The equations of the model give each possible next state a
particular probability. Anyone checking the simulation can
calculate those probabilities or use the exact published table.

Before an experiment begins, the team must publish which future
public random numbers it will use, how many steps it will run
and the rules for accepting measurements.

At each step, the scheduled public number determines which
state comes next. A quantum computer can independently run
the corresponding experiment and report its measurements.

The simulation records whether those measurements agree closely
enough with the model. If they do, the step carries verified
measurement evidence. If the hardware fails or produces
unsuitable measurements, the simulation can still advance using
the same public number, with the missing evidence recorded.

If the required public number cannot be authenticated, the
simulation must wait. It cannot choose a more convenient number.

This arrangement addresses a particular problem. A participant
who dislikes the next state cannot change it by submitting a
different measurement, changing a job label or withholding a
failed experiment. That protection depends on everyone using
the same previously fixed schedule and authentic public values.

The project has tested its checker against twenty historical
signed numbers from the US National Institute of Standards and
Technology. It has also reproduced simulated chains and tested
many deliberately incorrect records.

The next proposed hardware milestone is twenty consecutive
registered steps, with qualifying first-attempt quantum
measurements at eighteen or more. Every submission, including
failures and extra attempts, must be accounted for. Independent
checks must establish when the experiment was registered and
when each measurement became available.

That milestone has not yet been achieved.

Success would demonstrate that quantum measurement evidence
can be incorporated into a reproducible simulation under a
publicly fixed experiment plan. The public numbers would still
determine the physical path. The experiment would leave open
the separate questions of quantum computational advantage and
whether our own universe is a simulation.
~~~~

## Changes from v0.6 and reasons

| Change | Reason |
|---|---|
| Complete Genesis, Manifest, model and embedded Record layouts | Removes dependence on reading Python source to implement verification. |
| All BLAKE2b personalizations and initialization parameters | Prevents incompatible hashes across implementations. |
| Exact six-by-six reference-weight table | Allows independent deterministic selection and acceptance calculations. |
| Explicit state bytes, particle values and field-energy values | Makes inherited physical checks independently reproducible. |
| Exact histogram and acceptance arithmetic | Eliminates ambiguity concerning denominator, bit order, rounding and stored statistics. |
| Separate typed-builder and byte-path precedence | Resolves P1-C5R-04 and the new registered builder precedence finding. |
| Corrected direct selector overflow identifier | Distinguishes invalid selector arguments from advancement arithmetic overflow. |
| Immutable configuration snapshots | Preserves the committed circuit and registration configuration after opening. |
| Explicit rejection of unvalidated registration substitutes | Closes the newly demonstrated mutable-horizon bypass at the specification level. |
| Sidecar member validation before embedded decoding | Prevents mutable artifacts, uncontrolled exceptions and inconsistent rejection precedence. |
| Narrow missing-pulse definition | Prevents operational adapter faults from being described as missing evidence. |
| Separate canonicality and atomicity invariant labels | Avoids demanding otherwise unreachable public rejection branches. |
| Retained QRG6 registration-qualified pair | Preserves legacy record compatibility and binds registered meaning to independently validated configuration. |
| Explicit QRG5 historical classification | Prevents the older proof of concept from qualifying as strict registration. |
| Integrated BND1 authenticated beacon profile | Supplies exact descriptor, signed-message, RSA, output, linkage and archive rules in one contract. |
| Durable conflict suspension | Prevents an older clean snapshot or restart from silently restoring clearance. |
| Complete golden JSON interpretation | Allows a new verifier to consume stored artifacts directly. |
| Explicit independent-checker coverage requirements | Prevents expected answers or unverified metadata from being counted as independent verification. |
| Stronger steering experiment requirements | Requires genuine branches, actual returned states and meaningful candidate counts. |
| Mandatory selective-verification experiment | Prevents placeholder counters from being reported as experimental findings. |
| Expanded mutation obligations | Covers the latest registration, sidecar and experimental detection failures. |
| Complete conformance register | Makes implemented, partial and missing tests visible against 214 numbered vectors. |

**Final recommendation:** Adopt v0.7 as the proposed replacement specification after team review. Keep Registration A unfrozen. The highest-value next implementation work is strict QRG6 admission, independent verification of every embedded measurement field, and a genuine branching steering experiment. The existing core is strong enough to justify that next stage.
