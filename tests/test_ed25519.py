"""Pure-Python Ed25519: RFC 8032 section 7.1 vectors and rejection cases.

The module came from Grok (round 4 of the quantum-block chat); these tests
were written independently at our end.
"""

from __future__ import annotations

import pytest

from simtheory.quantum import ed25519

# (secret, public, message, signature), RFC 8032 section 7.1 TEST 1 to 3.
RFC8032 = [
    (
        "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
        "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
        "",
        "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
        "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b",
    ),
    (
        "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
        "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
        "72",
        "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
        "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00",
    ),
    (
        "c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
        "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
        "af82",
        "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac"
        "18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a",
    ),
]


@pytest.mark.parametrize(("secret", "public", "message", "signature"), RFC8032)
def test_rfc8032_vectors(secret: str, public: str, message: str, signature: str) -> None:
    sk, pk = bytes.fromhex(secret), bytes.fromhex(public)
    msg, sig = bytes.fromhex(message), bytes.fromhex(signature)
    assert ed25519.public_from_secret(sk) == pk
    assert ed25519.sign(sk, msg) == sig
    assert ed25519.verify(pk, msg, sig) is True


def _case() -> tuple[bytes, bytes, bytes]:
    secret, public, message, signature = RFC8032[2]
    return bytes.fromhex(public), bytes.fromhex(message), bytes.fromhex(signature)


def test_every_single_bit_flip_in_the_signature_is_rejected() -> None:
    pk, msg, sig = _case()
    for bit in range(512):
        bad = bytearray(sig)
        bad[bit // 8] ^= 1 << (bit % 8)
        assert ed25519.verify(pk, msg, bytes(bad)) is False, bit


def test_wrong_message_and_wrong_key_are_rejected() -> None:
    pk, msg, sig = _case()
    assert ed25519.verify(pk, msg + b"\x00", sig) is False
    assert ed25519.verify(pk, b"", sig) is False
    other = bytes.fromhex(RFC8032[0][1])
    assert ed25519.verify(other, msg, sig) is False


def test_s_plus_group_order_is_rejected() -> None:
    """The malleable twin (S + L) verifies under a lax check; it must not here."""
    pk, msg, sig = _case()
    s = int.from_bytes(sig[32:], "little") + ed25519.L
    assert s < 2**256
    assert ed25519.verify(pk, msg, sig[:32] + s.to_bytes(32, "little")) is False


@pytest.mark.parametrize("n", [0, 31, 33, 63, 65])
def test_wrong_lengths_are_rejected(n: int) -> None:
    pk, msg, sig = _case()
    assert ed25519.verify((pk + b"\x00")[:n], msg, sig) is False
    assert ed25519.verify(pk, msg, (sig + b"\x00")[:n]) is False


def test_non_canonical_point_encodings_are_rejected() -> None:
    pk, msg, sig = _case()
    # y = p + 1 encodes the same point as y = 1 but is not canonical.
    non_canonical = (ed25519.P + 1).to_bytes(32, "little")
    assert ed25519.verify(non_canonical, msg, sig) is False
    assert ed25519.verify(pk, msg, non_canonical + sig[32:]) is False
    # A y with no matching x is not a point at all.
    not_a_point = (2).to_bytes(32, "little")
    assert ed25519.verify(not_a_point, msg, sig) is False
