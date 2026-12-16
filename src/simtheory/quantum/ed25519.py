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
