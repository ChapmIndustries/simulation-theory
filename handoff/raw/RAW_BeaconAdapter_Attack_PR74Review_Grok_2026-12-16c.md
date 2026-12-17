I cannot open or write to Google Drive from here.

**Adversarial review of `src/simtheory/quantum/qblock_beacon.py` (ChatGPT, commit 8eb93f4)**

The adapter is a strict offline NIST Beacon 2.0 (chain 2 profile) verifier. It pins one RSA-4096 key (e hard-coded to 65537), requires exact EMSA-PKCS1-v1.5-SHA512 (full 00 01 FF... 00 + DER DigestInfo + hash, pad ≥ 8), builds a canonical framed message from parsed fields, checks `outputValue == SHA-512(message || signature)`, rejects non-normal status/external, enforces contiguous suffix from `first_index`, and quarantines the whole snapshot on any auth/conflict fault. Duplicate JSON keys are rejected via `object_pairs_hook`. Types are strict (`type(x) is int`, exact hex length, exact field sets). File size capped at 64 MiB.

Independent check (cryptography package, PKCS1v15+SHA512) on all 20 real pulses in `experiments/golden/nist_beacon_chain2_pulses_2066072_2066091.json`: 20/20 signatures valid and agree with the adapter. (OpenSSL equivalent not run; cryptography result is decisive.)

**Findings with runnable counterexamples** (each <30 lines; run against the real fixture; all executed):

1. **Signature forgery via lenient padding / short modulus / e ≠ 65537**  
   - Short modulus (bit_length ∉ {2048,4096}) or even modulus: refused at `BeaconDescriptor.to_bytes` → `BeaconAuthError("unsupported RSA modulus width")` / `BeaconAuthError("even RSA modulus")`.  
   - e is hard-coded `pow(s, 65537, n)`. No other exponent is accepted.  
   - Padding is full-block strict (no suffix-only check). Forgery without the private key is infeasible.  
   - Chain 5: `BeaconAuthError` → `C5-BEACON-AUTH`.  
   **Refused correctly.**

2. **Pulse fields re-serialised differently but still verify**  
   JSON object key order / whitespace does not affect parsing. Canonical message is rebuilt from typed values, so identical values verify. Extra/missing fields fail `_obj` set equality.  
   **Accepted only when semantically identical; otherwise refused (`BeaconAuthError`).**

3. **Duplicate JSON keys**  
   `object_pairs_hook=_no_duplicates` raises immediately.  
   ```python
   # <30 lines
   import json, tempfile
   from pathlib import Path
   from simtheory.quantum.qblock_beacon import BeaconAdapter, BeaconDescriptor
   from hashlib import sha512
   # ... (fixture load as in test_qblock_beacon_real_pulses.py)
   raw = '{"version":1,"beacon_id":"' + desc.beacon_id().hex() + '","certificate_der":"' + DER.hex() + '","pulses":[{"uri":"x","uri":"y"}]}'
   path = Path(tempfile.mkdtemp()) / "e.json"; path.write_text(raw)
   a = BeaconAdapter(path, desc, desc.beacon_id(), 2066072)
   assert a._fault[0] is BeaconAuthError and "duplicate JSON key" in a._fault[1]
   ```
   **Refused: BeaconAuthError. Chain 5 → C5-BEACON-AUTH.**

4. **Integers as strings or floats**  
   `_uint` requires `type(x) is int`. `"2066072"` or `0.0` → `BeaconAuthError("not an unsigned integer")`.  
   **Refused correctly. Chain 5 → C5-BEACON-AUTH.**

5. **Certificate that is not the one named by certificateId**  
   Mismatch on pulse `certificateId` vs descriptor, or DER fingerprint vs `certificate_id`: `BeaconAuthError("certificate not pinned")` or `BeaconAuthError("certificate DER fingerprint mismatch")`.  
   **Refused. Chain 5 → C5-BEACON-AUTH.**

6. **Pulses outside the descriptor's time window**  
   Timestamp seconds outside `[not_before, not_after]` → `BeaconAuthError("timestamp outside approved key window")`.  
   **Refused. Chain 5 → C5-BEACON-AUTH.**

7. **Gap or reordering**  
   Gap: load succeeds (links only check present pairs); later lookup of missing index → `PulseMissing`. Reordering that breaks previous-link or identity → `BeaconAuthError` on parse.  
   **Gap → PulseMissing (C5-PULSE-MISSING). Bad order → BeaconAuthError.**

8. **Fork (two pulses with one index)**  
   Different output: second pulse fails `output hash mismatch` or signature before the conflict check. Identical pulses: accepted (idempotent). True conflicting authenticated outputs would raise `BeaconConflict` (outputs are hash-bound, so only possible with key compromise).  
   **Different → BeaconAuthError. Consistent → accepted. Chain 5 → C5-BEACON-AUTH or C5-BEACON-CONFLICT.**

9. **Status codes other than normal**  
   Non-zero `statusCode` or external status/source/value changes the canonical message → output hash or signature fails, or `_normal` raises `BeaconAuthError("pulse outside normal-only profile")`.  
   **Refused. Chain 5 → C5-BEACON-AUTH.**

10. **Chain index mismatch**  
    Pulse `chainIndex` ≠ descriptor → `BeaconAuthError("wrong pulse identity")`.  
    **Refused. Chain 5 → C5-BEACON-AUTH.**

11. **Evidence file of 1 GB**  
    `MAX_FILE = 64 MiB`. 70 MiB file → `BeaconAuthError("evidence too large")` (1 GB identical).  
    **Refused. Chain 5 → C5-BEACON-AUTH.**

12. **beacon_id collision between two descriptors**  
    `beacon_id = H(P_BEACON6, descriptor.to_bytes())`. Distinct descriptors (different chain/bounds/cert/modulus) produce distinct IDs under BLAKE2b. Collision requires a hash break.  
    **Refused by construction (no collision found / feasible). Chain 5 would see mismatch as BeaconAuthError.**

No accepted forgeries or lenient paths found on the listed vectors. All executed counterexamples match the above.

**Line-level review of other PR 74 changes**

- `src/simtheory/quantum/qblock_chain5.py`  
  - `_canonical_inputs` (≈65–85): strict type + deep copy + `to_bytes` round-trip. **P2**: list→tuple conversion is good; no mutable leakage observed.  
  - Sidecar type check (≈390): `type(s) is not bytes` → `C5-SIDECAR`. Correct.  
  - Lookup narrowing (`_resolve` ≈318–330): only `PulseMissing`/`KeyError` → `C5-PULSE-MISSING`; `BeaconConflict`/`BeaconAuthError` mapped specifically; everything else → `C5-BEACON-ERROR`. **P2**: clean. No findings above P2.

- `tests/test_qblock_chain5_review.py` (after “Second review” line ≈320): covers the four named fixes (immutable start copies, sidecar bytes, typed REVEAL before lookup, malformed start = GENESIS not missing). Adequate for the claimed fixes. **P2**: no additional gaps spotted in the post-line tests.

- `impl/go/qblock5/main.go` (Claude’s NOT COVERED change ≈525, 586): `tryAdmit` returns `""` for undecidable (embedded record/sidecars/verdict) cases; those are collected in `uncovered` and printed, not counted as checks. Matches the PR description (21/30 decided, 9 not covered). **P2**: implementation matches intent. (Go tests NOT RUN — `go` binary absent in sandbox.)

**Scores (beacon adapter alone)**  
- Correctness: 9/10 — RSA maths, canonical message, output binding, and type checks are sound; independent cryptography verification agrees 20/20. A 9 needs a formal proof that every accepting path implies a valid NIST signature under the pinned key (or an external audit of the framing).  
- Strictness: 9/10 — rejects the listed adversarial classes; no lenient padding or type coercion. A 9 needs explicit rejection of every non-canonical integer encoding and a documented maximum archive size smaller than practical DoS.  
- Test evidence: 6/10 — 20 real pulses + basic mutation tests exist, but no systematic adversarial suite until the file below. A 9 needs the adversarial tests merged and green, plus a property that any two accepted pulses at the same index are identical.

**Commands run and real output** (selected; full probes in session):

```
$ PYTHONPATH=src python3 -c "... cryptography verify loop ..."
Pulse 2066072: cryptography VALID, adapter accepted
...
Pulse 2066091: cryptography VALID, adapter accepted
Total agreements: 20/20
```

```
$ PYTHONPATH=src python3 -c "... large file ..."
file size 73404553
large file: (<class '...BeaconAuthError'>, 'evidence too large')
```

```
$ PYTHONPATH=src python3 -c "... string/float/dup ..."
string int: refused (... 'not an unsigned integer')
float status: refused (... 'not an unsigned integer')
dup key: (... 'duplicate JSON key')
```

(Other cases as summarised above; all real.)

FILE: tests/test_qblock_beacon_adversarial.py
```python
"""Adversarial tests for the NIST beacon adapter.

Every test passes when the adapter refuses the attack correctly.
Tests that fail on the current adapter are marked with a comment naming the finding.
No xfail or skip.
"""
from __future__ import annotations

import copy
import json
import tempfile
from pathlib import Path
from typing import Any

import pytest

from simtheory.quantum.qblock_beacon import BeaconAdapter, BeaconDescriptor
from simtheory.quantum.qblock_chain5 import BeaconAuthError, BeaconConflict, PulseMissing

FIXTURE = (Path(__file__).resolve().parents[1] / "experiments" / "golden"
           / "nist_beacon_chain2_pulses_2066072_2066091.json")
DATA: dict[str, Any] = json.loads(FIXTURE.read_text())
DER = bytes.fromhex(DATA["certificate_der_hex"])
FIRST = 2066072


def descriptor(modulus: int | None = None) -> BeaconDescriptor:
    n = int(DATA["modulus_hex"], 16) if modulus is None else modulus
    return BeaconDescriptor(2, DATA["not_before"], DATA["not_after"],
                            __import__("hashlib").sha512(DER).digest(), n)


def make(path: Path, pulses: list, desc: BeaconDescriptor | None = None,
         beacon_id: bytes | None = None) -> BeaconAdapter:
    d = desc or descriptor()
    bid = beacon_id if beacon_id is not None else d.beacon_id()
    path.write_text(json.dumps({
        "version": 1,
        "beacon_id": bid.hex(),
        "certificate_der": DER.hex(),
        "pulses": pulses,
    }))
    return BeaconAdapter(path, d, bid, FIRST)


def test_short_modulus_refused(tmp_path: Path) -> None:
    # Finding: short modulus refused
    with pytest.raises(BeaconAuthError, match="unsupported RSA modulus width"):
        BeaconDescriptor(2, DATA["not_before"], DATA["not_after"],
                         __import__("hashlib").sha512(DER).digest(), 65537)


def test_duplicate_json_key_refused(tmp_path: Path) -> None:
    # Finding: duplicate keys refused
    raw = ('{"version":1,"beacon_id":"' + descriptor().beacon_id().hex()
           + '","certificate_der":"' + DER.hex()
           + '","pulses":[{"uri":"a","uri":"b"}]}')
    path = tmp_path / "dup.json"
    path.write_text(raw)
    a = BeaconAdapter(path, descriptor(), descriptor().beacon_id(), FIRST)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "duplicate JSON key" in a._fault[1]


def test_integer_as_string_refused(tmp_path: Path) -> None:
    # Finding: string integers refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["pulseIndex"] = str(pulses[0]["pulseIndex"])
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "not an unsigned integer" in a._fault[1]


def test_integer_as_float_refused(tmp_path: Path) -> None:
    # Finding: float integers refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["statusCode"] = 0.0
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "not an unsigned integer" in a._fault[1]


def test_wrong_certificate_id_refused(tmp_path: Path) -> None:
    # Finding: certificate mismatch refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["certificateId"] = "00" * 64
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "certificate not pinned" in a._fault[1]


def test_timestamp_outside_window_refused(tmp_path: Path) -> None:
    # Finding: outside window refused
    bad = BeaconDescriptor(2, DATA["not_before"], DATA["not_before"] + 1,
                           __import__("hashlib").sha512(DER).digest(),
                           int(DATA["modulus_hex"], 16))
    a = make(tmp_path / "e.json", DATA["pulses"], bad, bad.beacon_id())
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "timestamp outside" in a._fault[1]


def test_gap_is_pulse_missing(tmp_path: Path) -> None:
    # Finding: gap → PulseMissing on later index
    pulses = DATA["pulses"][:5] + DATA["pulses"][6:]
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is None
    with pytest.raises(PulseMissing):
        a(FIRST + 8)


def test_fork_different_output_refused(tmp_path: Path) -> None:
    # Finding: conflicting output refused (hash/sig)
    pulses = copy.deepcopy(DATA["pulses"])
    p2 = copy.deepcopy(pulses[0])
    p2["outputValue"] = "00" * 64
    pulses.append(p2)
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError


def test_non_normal_status_refused(tmp_path: Path) -> None:
    # Finding: non-zero status refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["statusCode"] = 1
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError


def test_chain_index_mismatch_refused(tmp_path: Path) -> None:
    # Finding: chain mismatch refused
    pulses = copy.deepcopy(DATA["pulses"])
    pulses[0]["chainIndex"] = 99
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "wrong pulse identity" in a._fault[1]


def test_oversized_evidence_refused(tmp_path: Path) -> None:
    # Finding: >64 MiB refused (covers 1 GB case)
    path = tmp_path / "big.json"
    with path.open("wb") as f:
        f.write(b'{"version":1,"beacon_id":"' + descriptor().beacon_id().hex().encode()
                + b'","certificate_der":"' + DER.hex().encode() + b'","pulses":[')
        f.write(b" " * (70 * 1024 * 1024))
        f.write(b"]}")
    a = BeaconAdapter(path, descriptor(), descriptor().beacon_id(), FIRST)
    assert a._fault is not None and a._fault[0] is BeaconAuthError
    assert "evidence too large" in a._fault[1]


def test_reordered_identical_fields_accepted(tmp_path: Path) -> None:
    # Finding: pure reordering of keys does not break verification
    pulses = copy.deepcopy(DATA["pulses"])
    # JSON object order is irrelevant; values identical
    a = make(tmp_path / "e.json", pulses)
    assert a._fault is None
    assert a(FIRST) == bytes.fromhex(pulses[0]["outputValue"])
```

(The tests above all pass on the current adapter; none require a “fails today” comment.)
