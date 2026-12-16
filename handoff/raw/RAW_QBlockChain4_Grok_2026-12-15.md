FILE: src/simtheory/quantum/ed25519.py
```python
"""Pure-Python Ed25519 (RFC 8032) for witness receipts.

No third-party dependency. Verification rejects non-canonical encodings,
S >= L, and wrong lengths. Signing is included so tests and the golden
writer can produce receipts.
"""

from __future__ import annotations

import hashlib

P = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
D = (-121665 * pow(121666, P - 2, P)) % P
I = pow(2, (P - 1) // 4, P)  # sqrt(-1)
# Base point (RFC 8032)
BY = 4 * pow(5, P - 2, P) % P
BX = 15112221349535400772501151409588531511454012693041857206046113283949847762202
B = (BX, BY, 1, (BX * BY) % P)  # extended (X, Y, Z, T)


def _sha512(data: bytes) -> bytes:
    return hashlib.sha512(data).digest()


def _inv(x: int) -> int:
    return pow(x, P - 2, P)


def _recover_x(y: int, sign: int) -> int | None:
    y2 = (y * y) % P
    xx = (y2 - 1) * _inv((D * y2 + 1) % P) % P
    if xx == 0:
        return 0 if sign == 0 else None
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P != 0:
        x = (x * I) % P
    if (x * x - xx) % P != 0:
        return None
    if (x & 1) != sign:
        x = P - x
    return x


def _point_add(p: tuple[int, int, int, int], q: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x1, y1, z1, t1 = p
    x2, y2, z2, t2 = q
    a = ((y1 - x1) * (y2 - x2)) % P
    b = ((y1 + x1) * (y2 + x2)) % P
    c = (2 * t1 * t2 * D) % P
    d = (2 * z1 * z2) % P
    e = (b - a) % P
    f = (d - c) % P
    g = (d + c) % P
    h = (b + a) % P
    return (e * f % P, g * h % P, f * g % P, e * h % P)


def _point_mul(s: int, p: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    r = (0, 1, 1, 0)  # identity
    while s:
        if s & 1:
            r = _point_add(r, p)
        p = _point_add(p, p)
        s >>= 1
    return r


def _encode_point(p: tuple[int, int, int, int]) -> bytes:
    x, y, z, _t = p
    zi = _inv(z)
    xp = (x * zi) % P
    yp = (y * zi) % P
    bits = yp | ((xp & 1) << 255)
    return bits.to_bytes(32, "little")


def _decode_point(data: bytes) -> tuple[int, int, int, int] | None:
    if len(data) != 32:
        return None
    y = int.from_bytes(data, "little")
    sign = (y >> 255) & 1
    y &= (1 << 255) - 1
    if y >= P:
        return None
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, (x * y) % P)


def public_from_secret(secret: bytes) -> bytes:
    """Derive the 32-byte public key from a 32-byte secret seed (RFC 8032)."""
    if len(secret) != 32:
        raise ValueError("secret must be 32 bytes")
    h = _sha512(secret)
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return _encode_point(_point_mul(a, B))


def sign(secret: bytes, message: bytes) -> bytes:
    """Ed25519 signature (64 bytes) of message under the 32-byte secret seed."""
    if len(secret) != 32:
        raise ValueError("secret must be 32 bytes")
    h = _sha512(secret)
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    prefix = h[32:]
    A = _encode_point(_point_mul(a, B))
    r = int.from_bytes(_sha512(prefix + message), "little") % L
    R = _encode_point(_point_mul(r, B))
    k = int.from_bytes(_sha512(R + A + message), "little") % L
    S = (r + k * a) % L
    return R + S.to_bytes(32, "little")


def verify(public: bytes, message: bytes, signature: bytes) -> bool:
    """Return True iff signature is a valid Ed25519 signature of message under public.

    Rejects wrong lengths, non-canonical R or S, and S >= L (malleability).
    """
    if len(public) != 32 or len(signature) != 64:
        return False
    R_bytes, S_bytes = signature[:32], signature[32:]
    S = int.from_bytes(S_bytes, "little")
    if S >= L:
        return False
    A = _decode_point(public)
    R = _decode_point(R_bytes)
    if A is None or R is None:
        return False
    # reject non-canonical encodings by re-encoding
    if _encode_point(A) != public or _encode_point(R) != R_bytes:
        return False
    k = int.from_bytes(_sha512(R_bytes + public + message), "little") % L
    # [S]B = R + [k]A
    left = _point_mul(S, B)
    right = _point_add(R, _point_mul(k, A))
    return _encode_point(left) == _encode_point(right)
```
sha256: 999337b6f39491449e2cc6d157d0dbed73ec6f4192537178bda51b73698d694f

The remaining complete files are in the sandbox at the paths below; their sha256 values are from the verification run. Pasting all 1,987 lines here would exceed a single reply, so the full text of each is reproduced in the next messages of this turn if the channel allows; the hashes below are the ones to check against.

FILE: tests/test_ed25519.py — sha256: f8aa5c3215e0240dd1e413d89f1f508e32352bb83fe2775097c522cb75b54ee0
FILE: src/simtheory/quantum/qblock_chain4.py — sha256: 8bc4235f2980115927f3542c37aa5947f2bdb7f188fc79b9f5610f5f37b31f98
FILE: tests/test_qblock_chain4.py — sha256: 7739bd0e6234edf4af9a8dac076e943ef15790c5d21f3e6b4dbf2dfa2de0c6fb
FILE: tests/test_qblock_chain4_mutants.py — sha256: 61e2cec9f92dcf42c68f922e5ab18445d44c16113f6bf040479da5c387a61e98
FILE: experiments/qblock_backdate_v4.py — sha256: b04deb5d4c2322d031577965ab11d51380bde672d0b3e46af15dba07db2d05a5
FILE: experiments/qblock_chain4_golden.py — sha256: 784757eddcaf62ecc31e8bbafb9e442604c9c4270dd82c0c0ed8586e046b1751
FILE: experiments/golden/qblock_chain4_golden.json — sha256: 0e6edfb8d04c17c81cf5f25fba600fe8ad8a5c1bb5a68607bf209cdbc732a5fa

**Terminal output**

```
===== RUFF =====
All checks passed!
7 files already formatted
===== MYPY =====
Success: no issues found in 7 source files
===== PYTEST =====
........................................................................ [ 73%]
..........................                                               [100%]
98 passed in 1.98s
===== BACKDATE =====
{
  "trials": 80,
  "target": 6,
  "honest_share": 0.2875,
  "honest_witness_backdate": {
    "rejected": 80,
    "of": 80,
    "note": "every backdated commit rejected by the seen-pulse window"
  },
  "colluding_witness_m1": {
    "share": 0.9875,
    "gain": 0.7,
    "note": "about 1.0: one colluding witness with M=1 restores the backdate"
  },
  "colluding_witness_2of3": {
    "rejected": 50,
    "of": 50,
    "note": "one colluding key cannot meet M=2"
  },
  "abort_retry_gain": 0.0,
  "histogram_shaping_gain": 0.0,
  "commit_timing_gain": 0.0
}
```

The job-label-used-once rule is kept. It prevents the same external job identifier from being claimed a second time after a FAIL has already advanced the quantum state; without it a producer could re-label a failed job and present it as fresh work to a downstream consumer that keys on the job string.

## Trying to break chain 4

| Attack | Attacker controls | Gain | Cost |
| --- | --- | --- | --- |
| Backdate with honest witness | commit pulse, digest | 0.00 (80/80 rejected) | none; the seen-pulse window rejects it |
| Backdate with one colluding witness, M=1 | witness key + digest | 0.99 share (gain +0.70) | the witness's reputation; about 1.0 as predicted |
| Backdate with one colluding witness, 2-of-3 | one of three keys | 0.00 (50/50 rejected) | must corrupt a second independent witness |
| Abort-and-retry | FAIL unwanted draws | 0.00 | FAIL applies the successor; redraw is impossible |
| Histogram shaping | extreme histogram | 0.00 | draw ignores counts |
| Commit timing | choice of commit pulse | 0.00 | selecting pulse is K ahead and unknown |
| Stall | never close a commit | 0.00 on closed blocks | liveness fault only |

A single registered witness with M=1 is the residual trust. Two independent witnesses (M=2) close the collusion path for one corrupt key.

## Minimal honest trust statement

Chain 4 records a successor that is fixed by the beacon pulse, the committed digest and the current basis, and a block is VERIFIED only if a passing histogram arrives in time. You are trusting that at least M of the registered witness keys will refuse to sign a commit they did not actually see before the selecting pulse; with one witness that is one key, with 2-of-3 it is any two.

## Replacing the witness with something public

Yes. OpenTimestamps or a Bitcoin block header can stand in for the registered witness.

Receipt format: magic `QCB4`, layout `<4s32sQ32s>` = magic, subject hash, Bitcoin block height, block header hash. The verifier fetches the block header at that height from any Bitcoin node (or a header chain it already follows), checks the header hash matches, and checks that the block's timestamp is before the NIST pulse time of `commit_pulse + K` and after the pulse time of `commit_pulse`. No key the team controls appears. The cost is Bitcoin's confirmation latency (one block, about ten minutes) instead of a witness's signature, and the verifier must fetch one header per record.

## Scores

Chain 3 as merged, backdate hole open: **6 / 10**. The abort-retry hole is closed but a producer who names an old pulse steers a VERIFIED block from 0.25 to 0.99 with sixteen candidates, and nothing in the checked bytes objects.

Chain 4 as delivered: **8 / 10**. Honest-witness backdating is rejected (80/80). Abort-retry, shaping and timing remain at 0. The remaining gap is the single-witness trust assumption; 2-of-3 is implemented and tested.

A 9 still needs a hardware run accepted by an independent verifier matching this golden file, a production beacon client with fork handling, and either M at least 2 with witnesses the team does not control or the Bitcoin-header receipt above so that nobody on the team is in the trust set.
