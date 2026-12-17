Google Drive is accessible from this session. I'm delivering all four complete repository files below, as requested, without modifying the repository or existing Drive documents.
Simulation Theory — Authenticated Public Randomness Beacon
Reviewed commit: e6eb3a399081f2c9f30ebf802cd80104d7880207
Date: December 16, 2026
Role: Physics modeller, contract author and implementation reviewer
Implementation validation
Real NIST pulse signatures verified20 / 20

Consecutive pulse linkages verified19 / 19

Automated tests18 / 18

Static analysisPASS
Ruff and mypy --strict

Actual historical beacon data and RSA verification were exercised. Prospective publication ordering, independent approval of the beacon trust root and registered quantum hardware execution remain separate requirements.

Recommendation: adopt NIST Randomness Beacon 2.0 for the first authenticated chain 5 experiment, with drand as the preferred candidate for a future decentralized beacon profile.

A significant empirical finding during this assignment is that the deployed NIST beacon's cryptographic serialization differs from the 2019 draft reference. I identified the differences and verified the deployed format against real historical pulses and OpenSSL.

Consequently, the implementation below contains a functioning, standard-library-only RSA signature verifier rather than an authentication placeholder.
PART 1 of 3 — Research note
The primary references are NIST's beacon documentation and draft NISTIR 8213, the drand protocol specification, and official League of Entropy network documentation. I also retrieved live provider metadata and historical NIST pulses directly. 

CSRC+3

FILE: docs/research/RESEARCH_AuthenticatedBeacon_ChatGPT_2026-12-16.md
# An authenticated public randomness beacon for quantum chain 5

Date: 2026-12-16
Status: Research and implementation recommendation
Repository: ChapmIndustries/simulation-theory
Reviewed commit: e6eb3a399081f2c9f30ebf802cd80104d7880207

## 1. Objective

Chain 5 removes producer-controlled record content from physical
successor selection. However, that property is conditional on
agreement about the selecting pulse.

A producer-controlled pulse table restores the producer's
opportunity to influence the physical trajectory.

The required replacement is an independently verifiable public
randomness source whose historical evidence can be archived and
checked without network access.

Three distinct properties are required:

1. Authenticity: the pulse originated under the approved beacon key.
2. Consistency: the pulse belongs to the specified beacon history.
3. Prospective registration: the experimental schedule was publicly
   committed before its first selecting pulse became available.

Neither the first nor the second property implies the third.

## 2. NIST Randomness Beacon 2.0

### 2.1. Pulse format

The NIST beacon is a centrally operated public randomness service.

Its nominal pulse period is 60 seconds. The deployed JSON
representation contains:

| Field | Role |
| --- | --- |
| uri | Pulse identity |
| version | Protocol version |
| cipherSuite | Cryptographic algorithm selection |
| period | Nominal interval, milliseconds |
| certificateId | Signing certificate identifier |
| chainIndex | Beacon chain identity |
| pulseIndex | Sequential pulse identity within the chain |
| timeStamp | Claimed UTC generation time |
| localRandomValue | 64-byte local random value |
| external.sourceId | External source commitment |
| external.statusCode | External source status |
| external.value | External contribution |
| listValues | Five historical hash references |
| precommitmentValue | Commitment to next local random value |
| statusCode | Pulse operational status |
| signatureValue | RSA signature |
| outputValue | Final 64-byte output |

For chain 5, outputValue is the correct randomness field, rather
than localRandomValue.

The final output incorporates the other pulse contents and the
signature.

Sources: [N1], [N2].

### 2.2. Historical linkage

The five historical reference values are:

- previous: output of the preceding emitted pulse;
- hour: first output in the preceding pulse's UTC hour;
- day: corresponding first output in its UTC day;
- month: corresponding first output in its UTC month;
- year: corresponding first output in its UTC year.

These references accelerate historical consistency checks.

The reference period is determined by the timestamp of the
PRECEDING pulse, not the current pulse.

Additionally:

    precommitmentValue[i] = SHA512(localRandomValue[i + 1])

This commitment potentially constrains alteration of the next
local contribution, but does not prevent all manipulation of the
final output.

The beacon necessarily possesses the next local contribution
before publishing its commitment.

Sources: [N1], sections 4.6 and 4.7.

### 2.3. Exact deployed signature encoding

There is an important difference between the 2019 draft and the
observed deployed service.

The draft specifies eight-byte length prefixes for non-integer
fields and a length-prefixed signature when computing the output.

That encoding did not reproduce the real pulse examined here.

The deployed encoding that did reproduce the real pulse is:

    U32(x) = unsigned 4-byte big-endian integer
    U64(x) = unsigned 8-byte big-endian integer
    F(x)   = U32(len(x)) || x

Text fields are encoded as UTF-8. Hexadecimal fields are decoded
into bytes before framing.

Define Z by concatenating, in this exact order:

    F(uri)
    F(version)
    U32(cipherSuite)
    U32(period)
    F(certificateId)
    U64(chainIndex)
    U64(pulseIndex)
    F(timeStamp)
    F(localRandomValue)
    F(external.sourceId)
    U32(external.statusCode)
    F(external.value)
    F(previous.value)
    F(hour.value)
    F(day.value)
    F(month.value)
    F(year.value)
    F(precommitmentValue)
    U32(statusCode)

Then:

    signatureValue = RSASSA-PKCS1-v1_5-SHA512(Z)

    outputValue = SHA512(Z || signatureValue)

The signature is appended without a length prefix when computing
outputValue.

The listValues URI strings are not independently signed fields.
The ordered reference values are signed.

The certificate identifier for the sampled current certificate
equals SHA512(canonical certificate DER), not the hash of its
downloaded PEM representation.

These observations agree with the deployed-format serialization
described in [N3]. They were tested independently against real
December 16, 2026 beacon data.

This distinction MUST be versioned in our adapter specification.
Do not implement speculative alternatives or try multiple
serializations until one happens to verify.

### 2.4. Offline verification of one pulse

An offline verifier needs:

1. The independently authorized beacon signing public key.
2. The frozen chain identity and certificate policy.
3. The archived pulse fields.
4. The corresponding certificate evidence.

It parses the pulse, reconstructs Z, verifies the RSA signature,
and recomputes outputValue.

It checks that the claimed pulse identity matches the requested
chain and index.

The RSA public key alone cannot establish that the key belongs to
NIST. That identity must be established during independent trust
root approval.

The signature also does not independently establish the actual
public release time.

### 2.5. Offline verification of consecutive pulses

For every pulse, verify the individual signature and output.

For consecutive pulse indices i and i+1, verify:

    previous.value[i+1] == outputValue[i]

    precommitmentValue[i] ==
        SHA512(localRandomValue[i+1])

Also verify chronology, period and status policy.

Where the referenced historical pulses are archived, verify
their output values against the signed skip references.

A short evidence window cannot independently reconstruct all
month and year references that precede it. Those checks require
additional authenticated historical records.

Two different correctly signed outputs at the same chain and
pulse index constitute authenticated conflicting evidence.

A signature failure is not evidence of authenticated equivocation.

### 2.6. Outages and missing pulses

The NIST reference allows consecutive numeric pulse indices to
be separated by a gap in UTC time.

The documented example in NISTIR 8213, Figure 5, describes a
service interruption spanning December 2018 to January 2019
during a U.S. government shutdown.

A skipped minute does not necessarily consume a pulse index.

The draft distinguishes delayed retrieval from a pulse that was
never emitted. It also defines status indications for interrupted
production and loss of the committed local randomness.

NIST's service notice for May 17, 2024 describes possible
temporary unavailability and subsequent availability of pulses
generated during the interruption.

Another important operational event is the official notice of
October 23, 2026:

Chain 2 pulses 1925734 through 1996050 inclusive reference the
wrong certificate identifier. NIST explains that the signing
certificate introduced in pulse 1996051 verifies those signatures.

That affects 70,317 pulse identities.

Our proposed initial profile deliberately disallows implicit
certificate substitution. Historical exceptions require a
separately reviewed, explicitly versioned profile.

Sources: [N1], [N2].

### 2.7. Trust and adversarial limitations

A verifier trusts:

- Independent authentication of the pinned NIST public key.
- NIST's random generation and protection of signing keys.
- SHA-512 and RSA signature security.
- No relevant early disclosure or operator collusion.
- Availability of authentic historical evidence.

A malicious or compromised operator could potentially influence
generation, withhold pulses, disclose future information or sign
conflicting histories.

Hash linkage makes independently witnessed history difficult to
rewrite undetectably. It does not eliminate the ability to create
a privately presented alternative history.

Archive comparison and independent publication witnesses remain
necessary.

## 3. drand / League of Entropy

### 3.1. General design

drand uses distributed key generation and threshold BLS
signatures.

A sufficient number of participating nodes combine signature
shares into a verifiable threshold signature associated with a
distributed public key.

For a fixed valid BLS key and message, the canonical signature
is unique. This substantially reduces a participant's ability to
choose among otherwise valid outputs for the same message.

The trust model is distributed instead of depending on a single
beacon operator.

### 3.2. Mainnet networks

The relevant networks are:

| Property | default | quicknet |
| --- | --- | --- |
| Mode | Chained | Unchained |
| Period | 30 seconds | 3 seconds |
| Genesis Unix seconds | 1595431050 | 1692803367 |
| Scheme | pedersen-bls-chained | bls-unchained-g1-rfc9380 |
| Signature group | G2 | G1 |
| Signature size | 96 bytes | 48 bytes |
| Public key size | 48 bytes | 96 bytes |
| Randomness size | 32 bytes | 32 bytes |

Default chain hash:

8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce

Quicknet chain hash:

52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971

The above metadata was retrieved from the public /info endpoints
during this assignment.

Sources: [D1], [D2], [D3].

### 3.3. Exact signed messages

Let r be the round number and U64BE its eight-byte big-endian
representation.

The chained scheme signs this 32-byte message:

    m_r = SHA256(previous_signature || U64BE(r))

The unchained scheme signs:

    m_r = SHA256(U64BE(r))

This ordering follows the implementation-level DigestMessage
function in the drand protocol specification.

The chained signature uses BLS12-381 with the provider's G2
hash-to-curve ciphersuite. Quicknet uses its RFC 9380-compliant
G1 scheme.

The verifier MUST use the exact selected scheme, group orientation,
point encoding, hash-to-curve domain separation and validation
requirements.

The published randomness is:

    randomness_r = SHA256(signature_r)

A correct hash alone is not evidence of a valid BLS signature.

Sources: [D1], [D3], [D4].

### 3.4. Offline verification of one round

Pin the approved chain information, including:

- Chain hash and network identity.
- Distributed public key.
- Scheme identifier.
- Genesis time and period.
- Genesis seed/group hash.

For a chained round, retain its previous_signature as well as
the round number and signature.

Reconstruct the signed message and perform the BLS verification
under the pinned group public key.

Require proper point encodings, subgroup checks and rejection
of invalid or identity points.

Then recompute SHA256(signature) and compare it with the
advertised randomness.

For quicknet, no previous signature is needed.

The drand chain-information hash is useful for identifying the
network, but the scheme must also be explicitly pinned.

### 3.5. Offline verification of a run

For the chained network:

1. Verify each individual BLS signature.
2. Verify exact requested round numbering.
3. Require previous_signature[r+1] == signature[r].
4. Check every advertised randomness hash.
5. Verify the genesis seed if replay starts at round one.

For quicknet:

1. Verify each signature against its own round.
2. Verify exact consecutiveness of the requested rounds.
3. Recompute every randomness value.

Quicknet has no cryptographic predecessor linkage to check.
A consecutive collection is a set of independently authenticated
rounds, not the equivalent of the NIST hash chain.

### 3.6. Mapping to chain 5

drand supplies 32 bytes, whereas chain 5 requires 64.

A possible future descriptor could define:

    pulse64 = SHA512(
        b"ST-DRAND-PULSE-V1\x00"
        || chain_hash_32
        || U64BE(round)
        || randomness_32
    )

This is domain-separated deterministic expansion, not an increase
from 256 to 512 bits of source entropy.

The mapping is not implemented or authorized by the NIST adapter
proposed in this report.

### 3.7. Timing and missed rounds

The nominal round schedule is:

    time(r) = genesis_time + (r - 1) * period

Unlike the NIST sequential pulse numbering, a drand round
corresponds to a predetermined nominal time.

The chained protocol supports catch-up after a network halt.
Rounds may become available after their nominal times.

A missing API response is not proof that a round was never
generated. Another relay may have the same authenticated signature.

Quicknet can authenticate individual later rounds without their
predecessors, but chain 5 must never substitute a later round for
its registered selecting round.

Source: [D1], catch-up and synchronization sections.

### 3.8. Trust and failure scenarios

The verifier trusts:

- Independent approval of the distributed public key and scheme.
- Secure distributed key generation and resharing.
- Fewer than a signing threshold of malicious participants.
- Timely participation of sufficient honest nodes.
- Correct BLS and hash-to-curve implementations.
- Appropriate clock and release-discipline assumptions.

A threshold compromise may permit early computation or deliberate
withholding.

In chained mode a compromised threshold may also sign different
messages using alternative predecessor histories.

In unchained mode the message for a round is fixed in advance.
Canonical BLS uniqueness prevents choosing multiple signatures
for that same message under the same key, assuming correct
cryptography and encoding.

Network relays can censor or delay delivery, but they cannot
fabricate a valid signature without the signing capability.

The deprecated fastnet network demonstrates a further failure
mode: a protocol implementation can be internally functional
while failing compatibility with the intended cryptographic
standard.

Source: [D3].

## 4. Prospective schedule registration

There is no cryptographically guaranteed maximum future time for
which either service promises to remain operational.

The safe registration horizon must satisfy:

1. All scheduled indices fit the chain 5 uint64 domain.
2. The first index is still unpublished at registration.
3. Independent publication evidence is available.
4. The descriptor remains authorized over the intended run.
5. The complete experiment horizon is frozen.
6. A missed pulse cannot be substituted.
7. Every aborted or incomplete registration remains in the census.

For NIST, use sequential pulse indices. An exact future wall-clock
release cannot be guaranteed because interruptions may delay the
appearance of those indices.

For drand, nominal future round times can be calculated directly,
but nominal time is not independently authenticated public release
time.

For the first NIST experiment, recommend an intentionally short
horizon: no more than 20 selecting pulses, with a several-minute
publication margin before the first selection.

This is an engineering recommendation, not a theorem about
unpredictability or availability.

Do not register a schedule across the known expiration date of
the pinned certificate. Earlier certificate rotation is also
possible.

## 5. Recommendation

Use NIST v2 for the first independently authenticated experiment.

Reasons:

- Its native output is exactly 64 bytes.
- It provides explicit predecessor and precommitment checks.
- Real historical evidence is accessible.
- Its deployed RSA signature format can be verified with the
  Python standard library.
- A pinned-key implementation has a small, inspectable
  cryptographic boundary.

Use the conservative normal-operation profile defined in
SPEC_BeaconAdapter_v0.1.

For a longer-term, payment-bearing or decentralized trajectory
system, investigate a separately approved drand profile.

I would favor quicknet where distributed unpredictability and
verification of individual rounds matter more than native
predecessor linkage. The default chained network better fits
applications specifically requiring sequential linked evidence.

Neither profile should be called trustless.

## 6. Empirical result

Twenty real NIST chain 2 pulses were retrieved:

    first index: 2066072
    last index:  2066091
    first time:  2026-12-16T13:10:00.000Z
    last time:   2026-12-16T13:29:00.000Z

The proposed adapter verified:

- 20 RSA signatures under the retrieved and pinned candidate key.
- 20 SHA-512 output constructions.
- 19 consecutive predecessor linkages.
- 19 consecutive local randomness precommitments.
- Normal-operation status and minute spacing.

This is a real historical cryptographic verification result.

It is not a prospectively registered hardware experiment.

The candidate certificate/key binding requires independent
project approval before the descriptor may authorize registration.

No quantum hardware was used.

## 7. Sources

All online sources accessed 2026-12-16.

[N1] NISTIR 8213, initial public draft, May 2019:
https://nvlpubs.nist.gov/nistpubs/ir/2019/NIST.IR.8213-draft.pdf

[N2] NIST Randomness Beacon 2.0 service documentation and notices:
https://csrc.nist.gov/Projects/interoperable-randomness-beacons/beacon-20

[N3] Chainpoint NIST beacon verifier, deployed-format implementation:
https://github.com/chainpoint/nist-randomness-beacon/blob/master/index.js

[D1] drand protocol specification:
https://docs.drand.love/docs/specification/

[D2] drand developer documentation and HTTP API:
https://docs.drand.love/developer/
https://docs.drand.love/developer/API-v1/drand-http-api/

[D3] League of Entropy quicknet launch and interoperability notes:
https://docs.drand.love/blog/2023/10/16/quicknet-is-live/

[D4] drand cryptography:
https://docs.drand.love/docs/cryptography/

Provider metadata:

https://api.drand.sh/8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce/info

https://api.drand.sh/52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971/info

NIST sample range:

https://beacon.nist.gov/beacon/2.0/chain/2/pulse/2066072
https://beacon.nist.gov/beacon/2.0/chain/2/pulse/2066091

Pinned project references:

https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/e6eb3a399081f2c9f30ebf802cd80104d7880207/runs/2026-12-16_qblock_chain5_review_fixes.md

https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/e6eb3a399081f2c9f30ebf802cd80104d7880207/docs/contracts/CONTRACT_QuantumBlock_v0.6.md

https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/e6eb3a399081f2c9f30ebf802cd80104d7880207/src/simtheory/quantum/qblock_chain5.py


The NIST service's documented certificate mismatch is particularly relevant to this project because a permissive verifier could silently change its trust root. The deployed serialization discrepancy is independently corroborated by another NIST verifier implementation. 

CSRC+2

The drand signed-message ordering and catch-up behavior follow its implementation-level protocol documentation rather than relying solely on its conceptual description of BLS. 

drand+2

PART 2 of 3 — Beacon adapter specification
FILE: docs/contracts/SPEC_BeaconAdapter_v0.1.md
# SPEC_BeaconAdapter v0.1

Date: 2026-12-16
Status: Proposed; reference implementation and live evidence tested
Applies to: CONTRACT_QuantumBlock_v0.6, chain 5
Profile: BND1 — NIST Randomness Beacon 2.0 deployed normal operation

## 1. Scope

This specification defines a deterministic, offline adapter for
the NIST Randomness Beacon 2.0.

The adapter supplies:

    pulse_lookup(index: int) -> bytes

where the returned immutable bytes have length exactly 64.

It does not change the successor function, quantum block format,
registration format or settlement semantics.

The adapter MUST use the existing exception classes defined in
simtheory.quantum.qblock_chain5.

No additional Python runtime dependencies are required.

## 2. BeaconDescriptor

### 2.1. Canonical encoding

The byte artifact behind beacon_id is named BeaconDescriptor.

Its fixed header is encoded using:

    struct.Struct("<4sIQQQ64sH")

The header is followed by the unsigned RSA modulus, encoded
as an exactly sized big-endian byte string.

| Offset | Length | Encoding | Meaning |
| ---: | ---: | --- | --- |
| 0 | 4 | bytes | Magic BND1 |
| 4 | 4 | uint32 LE | Version, exactly 1 |
| 8 | 8 | uint64 LE | NIST chain index |
| 16 | 8 | uint64 LE | Approved not-before Unix second |
| 24 | 8 | uint64 LE | Approved not-after Unix second |
| 32 | 64 | bytes | SHA512 of approved certificate DER |
| 96 | 2 | uint16 LE | RSA modulus byte length |
| 98 | variable | bytes BE | RSA public modulus |

Allowed modulus widths:

- 256 bytes (2048 bits).
- 512 bytes (4096 bits).

The modulus MUST be positive, odd and have the full specified
bit length.

The RSA public exponent is fixed at 65537.

Descriptor lengths are therefore exactly 354 or 610 bytes.

The chain index MUST be positive. Both time bounds are unsigned
Unix seconds and the lower bound MUST NOT exceed the upper.

No padding, trailing bytes or extension fields are allowed.

Integer-valued Python fields MUST reject booleans.

### 2.2. Beacon identity

Use the existing project hash function H:

    P_BEACON6 = b"st-qb-c6-beacon"

    beacon_id = H(P_BEACON6, BeaconDescriptor.to_bytes())

H is BLAKE2b-256 with the supplied personalization string.

The exact descriptor bytes MUST be published alongside the
Registration and preserved for replay.

### 2.3. Implicit fixed profile parameters

The BND1 discriminator and version commit to the following
semantics in this specification:

- Source: NIST Randomness Beacon 2.0.
- Namespace: the descriptor's chain index.
- Pulse-index definition: provider pulseIndex.
- Pulse period: 60000 milliseconds.
- Cipher suite: 0.
- Authentication algorithm: strict RSA PKCS#1 v1.5 with SHA-512.
- Deployed wire format: four-byte length prefixes.
- Public exponent: 65537.
- Randomness extraction: decoded outputValue.
- Certificate policy: exactly one independently approved
  certificate fingerprint and corresponding public key.
- Operational policy: normal status only.
- External contribution policy: all external fields zero.
- Adapter version: this immutable BND1 specification.
- Archive and conflict policy: sections 5 through 7.
- Publication evidence policy: section 8.
- Unpredictability assumptions: section 9.

A change to any fixed parameter requires a new profile version.

## 3. Independent trust policy

The descriptor MUST NOT be trusted merely because its hash
appears in a producer-supplied Registration.

Before authorization, the project trust authority MUST establish:

1. Authenticity of the certificate as a NIST beacon certificate.
2. Its exact DER SHA-512 fingerprint.
3. Its RSA modulus and exponent.
4. Appropriate certificate validity bounds.
5. Authorization of the specified NIST chain.
6. The applicability of the deployed wire format.

The independently authorized descriptor bytes MUST be compared
with the exact registration.beacon_id commitment.

No certificate obtained from an untrusted evidence file may
authorize its own key.

The reference adapter verifies signatures using the independently
supplied descriptor. It does not itself parse X.509 certificates,
validate certification paths, check revocation services or
establish that NIST owns the pinned key.

The archived certificate DER MUST match the independently
approved certificate fingerprint.

The independent approval step, not the archive, establishes
the binding between the fingerprint and RSA public key.

### 3.1. Rotation

No automatic key or certificate rotation is permitted.

A change of certificate identifier, public key, approved
validity bounds or NIST chain requires a distinct descriptor
and a new Registration.

An incomplete registration remains incomplete.

A certificate mismatch MUST NOT trigger a retry using a
different certificate or verification algorithm.

The documented historical NIST certificate-identifier exception
is intentionally unsupported by BND1.

## 4. Pulse identity and extraction

### 4.1. Index

The canonical chain 5 index is exactly the NIST pulseIndex,
within the chain specified in the descriptor.

BND1 supports indices 2 through 2^64 - 1 inclusive.

Pulse one is outside this profile because genesis and
cross-chain linkage have different semantics.

The pulse URI MUST equal:

    https://beacon.nist.gov/beacon/2.0/chain/{chain}/pulse/{index}

where the integers are ordinary decimal without leading zeros.

### 4.2. Extraction

    pulse64 = hex_decode(pulse.outputValue)

Exactly 64 bytes MUST be produced.

No truncation, expansion, padding or further hashing is applied.

The callback MUST NOT return outputValue until all relevant
authentication and archive checks succeed.

## 5. Pulse authentication

### 5.1. Parsing

The format is the NIST version 2 JSON pulse object.

The parser requires the exact recognized field set:

    uri
    version
    cipherSuite
    period
    certificateId
    chainIndex
    pulseIndex
    timeStamp
    localRandomValue
    external
    listValues
    precommitmentValue
    statusCode
    signatureValue
    outputValue

Unknown, missing or duplicate fields are refused.

Hexadecimal values accept ASCII upper- or lowercase characters
only; whitespace, prefixes and odd lengths are refused.

All hash/value fields contain exactly 64 decoded bytes.

The signature must equal the RSA modulus width.

All unsigned integers are strictly typed and bounded.

Timestamps MUST have the exact deployed UTC-minute form:

    YYYY-MM-DDTHH:MM:00.000Z

They must be valid calendar timestamps and lie within the
approved descriptor bounds.

### 5.2. Ordered historical references

Exactly five listValues entries are required, in this order:

    previous, hour, day, month, year

Each entry has exactly these fields:

    uri, type, value

The reference URI must identify a positive earlier pulse in
the same chain.

For the previous entry, its index must equal pulseIndex - 1.

The URI strings and type labels are metadata. The ordered
reference hash values, not their URI strings, enter the signed
message.

A verifier MUST NOT treat an unverified URI target claim as
independently authenticated historical evidence.

### 5.3. Signature message

Define:

    U32BE(x) = x.to_bytes(4, "big")
    U64BE(x) = x.to_bytes(8, "big")
    FRAME(x) = U32BE(len(x)) || x

The bytes Z are:

    FRAME(UTF8(uri))
    || FRAME(UTF8(version))
    || U32BE(cipherSuite)
    || U32BE(period)
    || FRAME(certificateId)
    || U64BE(chainIndex)
    || U64BE(pulseIndex)
    || FRAME(UTF8(timeStamp))
    || FRAME(localRandomValue)
    || FRAME(external.sourceId)
    || U32BE(external.statusCode)
    || FRAME(external.value)
    || FRAME(previous.value)
    || FRAME(hour.value)
    || FRAME(day.value)
    || FRAME(month.value)
    || FRAME(year.value)
    || FRAME(precommitmentValue)
    || U32BE(statusCode)

All hexadecimal values in this formula refer to decoded bytes.

BND1 intentionally specifies the observed deployed encoding,
not the different eight-byte framing described in the 2019
NIST reference draft.

### 5.4. Signature verification

Check strict RSASSA-PKCS1-v1_5 with SHA-512.

Let:

    n = approved modulus
    e = 65537
    k = modulus length in bytes
    s = unsigned big-endian signature integer

Require:

    len(signature) == k
    0 <= s < n

Construct:

    T = DER_SHA512_DIGESTINFO_PREFIX || SHA512(Z)

where the prefix is the following exact hex:

    3051300d060960864801650304020305000440

Construct the expected encoding:

    EM = 00 || 01 || FF...FF || 00 || T

The FF padding length is k - len(T) - 3 and MUST be at least 8.

Compute:

    actual = I2OSP(pow(s, e, n), k)

Require equality of the complete actual and expected encodings.

Suffix-only matching, permissive ASN.1 parsing, alternative
hash algorithms and automatic fallback are prohibited.

### 5.5. Output verification

Require:

    outputValue == SHA512(Z || signatureValue)

signatureValue is appended as raw decoded bytes without an
additional length prefix.

### 5.6. Normal-operation restrictions

After signature authentication:

    statusCode == 0
    external.statusCode == 0
    external.sourceId == ZERO64
    external.value == ZERO64

BND1 intentionally rejects abnormal status, external-source
participation and time-gap cases.

A valid signature on an unsupported operational pulse does not
make the pulse admissible under BND1.

This policy is conservative and may reduce availability.

## 6. Offline evidence file

### 6.1. File structure

The evidence file is UTF-8 JSON, at most 64 MiB.

The root object has exactly four fields:

    {
      "version": 1,
      "beacon_id": "<64 hexadecimal characters>",
      "certificate_der": "<hexadecimal DER certificate>",
      "pulses": [
        { ... complete NIST pulse object ... }
      ]
    }

Here the abbreviated pulse object is illustrative; actual
evidence MUST contain every required field from section 5.1.

The pulses array contains raw inner pulse objects, without
their outer API response wrappers.

The descriptor is an independently supplied byte artifact,
not a trust root taken from this JSON file.

The registered beacon_id is independently supplied and MUST
equal both the descriptor hash and the evidence-file identity.

JSON object key order and pulse-array order are irrelevant.

Duplicate JSON keys are invalid.

Repeated identical normalized pulses are idempotent.

### 6.2. Snapshot verification

An adapter loads one bounded evidence snapshot.

For every supplied pulse, it verifies syntax, identity,
signature and output construction.

If two valid, different outputs are established for the same
pulse identity, quarantine the snapshot.

A malformed or unauthenticated pulse also quarantines the
snapshot.

Once created, the adapter's resolved evidence is immutable.
It performs no network request or subsequent evidence-file read
during lookup.

A refreshed archive creates a new snapshot and adapter.

### 6.3. Consecutive-pulse checks

For each pair of available adjacent indices:

    p.index == previous.index + 1
    p.timestamp - previous.timestamp == 60 seconds
    p.previous.value == previous.outputValue

    SHA512(p.localRandomValue)
        == previous.precommitmentValue

For every skip reference whose claimed target is available in
the evidence snapshot, check the referenced output.

For known UTC bucket boundaries, verify the correct first-pulse
reference.

Require stable skip references while the preceding pulses remain
in the same relevant UTC bucket.

Where the referenced pulse is available, check that its UTC
bucket corresponds to the preceding pulse's bucket.

Historical references preceding or absent from the evidence
window are not independently reconstructed by this adapter.

The signed reference values are authenticated, but full
historical skiplist verification needs additional evidence.

### 6.4. Required contiguous interval

The verifier passes a first_index separately.

For registered replay, first_index MUST equal the registered
anchor_index.

The archive must contain the anchor and every intermediate
provider pulse through every selecting index being verified,
including pulses not selected because stride exceeds one.

The usable interval is the contiguous verified prefix starting
at first_index.

If an intermediate index is absent, all subsequent indices
beyond that gap remain unavailable until the missing evidence
is obtained.

Extra historical records may be included to support skip
reference verification.

A provider-signed pulse after a real operational gap is refused
under this normal-only profile.

### 6.5. Archive completeness and equivocation

The adapter cannot detect evidence deliberately omitted from
its input.

A project-operated archival process MUST retain responses from
independent observers and compare overlapping evidence.

A subsequently established authenticated conflict suspends
previously admitted affected registrations as required by
CONTRACT_QuantumBlock_v0.6.

A previously valid isolated snapshot must not override a
subsequently established authenticated conflict.

## 7. Adapter outcomes

| Condition | Callback result | Chain 5 rejection |
| --- | --- | --- |
| Authenticated, admissible pulse | 64 immutable bytes | None |
| Requested pulse absent | PulseMissing | C5-PULSE-MISSING |
| Required intermediate pulse absent | PulseMissing | C5-PULSE-MISSING |
| Two distinct authenticated values for one identity | BeaconConflict | C5-BEACON-CONFLICT |
| Invalid signature, identity, hash or evidence structure | BeaconAuthError | C5-BEACON-AUTH |
| Unsupported certificate, time, operational status or broken links | BeaconAuthError | C5-BEACON-AUTH |
| File absent, inaccessible or operational I/O failure | OSError | C5-BEACON-ERROR |
| Returned value not exactly immutable 64-byte bytes | Core-chain format check | C5-BEACON-FORMAT |
| Stored select_value differs from an authenticated value | Core-chain mismatch check | C5-BEACON-MISMATCH |

A missing archive file is distinct from an absent pulse
within a readable evidence archive.

An unauthenticated competing value is not a BeaconConflict.

At registration admission, descriptor mismatch or unapproved
trust policy is C6-REG-BEACON.

An absent, mismatched or unauthenticated anchor is C6-REG-ANCHOR.

Authenticated conflict additionally suspends the registration.

Missing or invalid publication proof is handled by
C6-REG-PUBLICATION or C6-REG-PROSPECTIVE as appropriate.

## 8. Prospective registration and publication evidence

A signed provider timestamp is authenticated content, not
independent proof of public release time.

The pulse evidence JSON is therefore insufficient by itself
to clear registered advancement.

Separately preserve the independently verifiable publication
evidence required by contract sections 2.10 and 3.16.

For every registered experiment, this evidence must bind:

- The exact registration_hash.
- The experiment identity.
- The descriptor and policy artifact identities.
- The authenticated public registration event.
- The anchor pulse identity and output.
- The first selecting pulse identity and output.
- Independently established release/publication ordering or
  conservative time intervals.
- Verification material under the approved publication policy.

The ordering requirement remains:

    anchor_release <= registration_publication
        < first_select_release

A witness's first observation of a pulse is not proof that
the pulse could not have been known earlier.

Where interval evidence is used, apply the conservative
non-overlap rules of contract section 3.16.11.

BND1 does not supply a publication-log implementation or an
independent public-release attestation format.

Those are separate registration admission prerequisites.

The adapter may be used for historical replay before those
prerequisites are completed, but the replay cannot be called
a prospectively registered experiment.

## 9. Unpredictability and operator assumptions

Authentication guarantees neither statistically unbiased
generation nor absence of early disclosure.

BND1 trusts NIST's signing infrastructure and randomness
generation subject to the assumptions documented in the
associated research note.

A source outage, censorship or intentional withholding can
prevent chain advancement.

No recovery rule may substitute a different selecting index,
pulse value, certificate, beacon or schedule.

## 10. Reference interface

    descriptor = BeaconDescriptor.from_bytes(approved_bytes)

    adapter = BeaconAdapter(
        evidence_path,
        descriptor,
        registration.beacon_id,
        registration.anchor_index,
    )

The adapter is callable and can be passed directly as the
Chain5 pulse_lookup.

The calling registration layer independently approves the
descriptor, verifies the anchor value, and checks publication
ordering.

Passing the adapter into Chain5.start does not itself establish
registration admission.

## 11. Conformance tests and vectors

The reference test suite SHALL exercise at least:

B01. Descriptor roundtrip and exact canonical framing.
B02. Valid strict RSA signature.
B03. Wrong signed message rejected.
B04. Signature integer outside RSA range rejected.
B05. Signature of wrong length rejected.
B06. Valid consecutive synthetic signed pulses.
B07. Idempotent duplicate and order independence.
B08. Missing scheduled pulse.
B09. Missing intermediate pulse blocks later lookup.
B10. Missing first/anchor pulse blocks the usable interval.
B11. Output modification rejected.
B12. Signed-field modification rejected.
B13. Two independently valid differing outputs cause conflict.
B14. Unauthenticated competing value causes authentication error.
B15. Signed but wrong predecessor rejected.
B16. Signed but wrong precommitment rejected.
B17. Incorrect skip reference at a known bucket boundary.
B18. Signed abnormal status rejected.
B19. Descriptor and certificate substitution rejected.
B20. Duplicate JSON keys rejected.
B21. Boolean index rejected.
B22. Missing archive is operational error.
B23. Rehashed invalid signature rejected.
B24. Actual chain 5 rejection mapping.
B25. File modification/deletion after load cannot change lookup.

Produce a cross-language golden artifact containing:

- Exact descriptor bytes and beacon_id.
- Complete raw pulse objects.
- Signature message bytes or hashes of those bytes.
- Expected output values.
- Predecessor/precommitment relations.
- Expected rejection for each negative vector.
- The complete candidate certificate DER.

A future independent implementation must reproduce these vectors
without consulting the Python implementation at replay time.

## 12. Real historical conformance window

Candidate NIST profile:

    chain_index = 2
    not_before = 1792540800
    not_after  = 1805587199
    exponent   = 65537

Certificate fingerprint:

5b6386e6ac8a993bac8d99d6549deda44af82f2fa4a0e9c0025b6474ab0cbfcab67bfff264fda41aac003b0c9ee7fb77d2938dc0f286fb73cc8fa79864ec0c18

Reference descriptor length:

    610 bytes

Reference candidate beacon_id:

ae2fc7e88420a17f75bb9dc7a6ae5312ce8409b2816600bae536317ae6a7953b

Historical range:

    2066072 through 2066091 inclusive

First expected canonical output:

3f81638c500bb0709ad00e0d00e4180d8fbdf50ddd3428bc5c6336502fbd3f16ee6f4ac606c6a523822e6fa37c443c5d37ccc704a1c80073e72b95e2fa6a59fa

Last expected canonical output:

457778a0a4f69d4e5f114bd1c0638f4973c54bad4e2f30e219b926391524807e6149fb6eaecb304b6beca64f066d1058eea5b1a183c74846884deee8db819491

These are candidate trust-root conformance values, not a
declaration of independent approval.

## 13. Remaining production gates

The reference implementation verifies real signatures under
a pinned RSA public key.

Before production registered admission:

1. Independently approve the descriptor/key/certificate binding.
2. Archive the real evidence and candidate descriptor.
3. Produce the complete cross-language golden artifact.
4. Connect descriptor authorization and anchor authentication
   to registration admission.
5. Establish approved publication evidence and prospective
   ordering.
6. Add independent archive comparison and conflict monitoring.
7. Conduct a prospectively registered hardware experiment.

The project MUST NOT claim that these remaining gates were
completed solely because the offline RSA verifier passes.


PART 3 of 3 — Complete implementation and tests
The implementation uses modular exponentiation and strict PKCS#1 v1.5 encoding comparison to verify real RSA signatures. It has no permissive authentication mode and does not treat a valid output hash as sufficient authentication.
3A. Beacon adapter
FILE: src/simtheory/quantum/qblock_beacon.py
"""Offline NIST v2 deployed-wire profile; no network or certificate discovery.The caller supplies an independently approved descriptor AND registered ID.RSA verifies pulse origin under its pinned key, not publication time,entropy quality, certificate-path validity, or completeness of an archive."""from __future__ import annotationsimport jsonimport reimport structfrom collections.abc import Mappingfrom dataclasses import dataclassfrom datetime import UTC, datetimefrom hashlib import sha512from hmac import compare_digestfrom pathlib import Pathfrom types import MappingProxyTypefrom typing import castfrom simtheory.ledger import Hfrom simtheory.quantum.qblock_chain5 import (    BeaconAuthError,    BeaconConflict,    PulseMissing,)P_BEACON6 = b"st-qb-c6-beacon"BASE = "https://beacon.nist.gov/beacon/2.0"LINKS = ("previous", "hour", "day", "month", "year")U64_MAX = 2**64 - 1MAX_FILE = 64 * 1024 * 1024_SHA512_DI = bytes.fromhex("3051300d060960864801650304020305000440")_DESC = struct.Struct("<4sIQQQ64sH")_FIELDS = {    "uri", "version", "cipherSuite", "period", "certificateId",


3B. Automated tests
The tests construct their own synthetic, cryptographically signed NIST-style chain using a deliberately public RSA test key. They exercise both valid and invalid signatures, authenticated conflicts, broken linkage and the existing chain 5 admission path.

FILE: tests/test_qblock_beacon.py
"""Synthetic signed chains; the deliberately public test key is NOT NIST."""from __future__ import annotationsimport jsonimport tempfileimport unittestfrom datetime import UTC, datetime, timedeltafrom hashlib import sha512from pathlib import Pathfrom typing import Anyfrom simtheory.quantum import qblock as qbfrom simtheory.quantum.qblock_beacon import (    BeaconAdapter,    BeaconDescriptor,    verify_signature,)from simtheory.quantum.qblock_chain5 import (    BeaconAuthError,    BeaconConflict,    Chain5,    PulseMissing,    Reject,)# Test-only 2048-bit RSA key generated once with OpenSSL; never authorize it.N = int(    "be5dc0b2f6378869b7c0819b71bbb363ff2e62c9a2bcf98719640c56781863102"    "de61f20a87419cb30a92fa36e216dfb3c59467b636c7d51bf41acf62837f34685"    "1433d979901c1adb66aa76104a923667ee448be6f3cb8bcb08a70a51fe980fedc"    "305306cbf6d0a781902fa51416c577b250091ee83920bdc7b8f44709357664803"    "ea513b865a0b686c7ee53580da809af0f2822424fbe2cbc6820233e4827ed4bb"    "26f70c3d9b5423e5349c406d2f0bf9cb73825a121e79f01ead68ce25d6e63cd"    "93528b2f6a574ccd09f11f3176b786c9f85f3b5047f9d6a66877683a6429f918"    "2553298799a2ff8c5153d5389bce5bc8d34f8467bb06dfb141859b2540607", 16)


3C. Reproducing the real historical fixture
These are the same 20 consecutive pulses retrieved and verified during this assignment. Using a fixed historical interval rather than latest makes the experiment reproducible.

Claude should run the following commands from the repository root.
Download the 20 real pulses
mkdir -p scratch/pulses

base=https://beacon.nist.gov/beacon/2.0
export base

seq 2066072 2066091 | xargs -P 8 -I{} sh -c \
  'curl -fsSL --retry 2 --max-time 25 "$base/chain/2/pulse/$1" -o "scratch/pulses/$1.json"' sh {}

id=5b6386e6ac8a993bac8d99d6549deda44af82f2fa4a0e9c0025b6474ab0cbfcab67bfff264fda41aac003b0c9ee7fb77d2938dc0f286fb73cc8fa79864ec0c18

curl -fsSL --max-time 25 \
  "$base/certificate/$id" \
  -o scratch/cert.pem

openssl x509 \
  -in scratch/cert.pem \
  -outform DER \
  -out scratch/cert.der

ls scratch/pulses | wc -l

sha512sum scratch/cert.der

openssl x509 \
  -in scratch/cert.pem \
  -noout -subject -issuer -dates -modulus


The certificate is downloaded separately because its contents are trust-root evidence, not another randomness pulse.
Assemble and verify the offline fixture
The following command was actually executed against the downloaded data. OpenSSL is used only to extract the public modulus from the certificate when assembling the fixture. The runtime adapter performs RSA verification using Python's standard library.
PYTHONPATH=src python - <<'PY'
import json, subprocess
from hashlib import sha512
from pathlib import Path
from simtheory.quantum.qblock_beacon import BeaconAdapter, BeaconDescriptor

der = Path('scratch/cert.der').read_bytes()

n = int(
    subprocess.check_output(
        ['openssl', 'x509', '-in', 'scratch/cert.pem', '-noout', '-modulus'],
        text=True
    ).strip().split('=')[1],
    16
)

d = BeaconDescriptor(
    2,
    1792540800,
    1805587199,
    sha512(der).digest(),
    n
)

pulses = [
    json.loads(f.read_text())['pulse']
    for f in sorted(Path('scratch/pulses').glob('*.json'))
]

path = Path('scratch/evidence.json')

path.write_text(
    json.dumps(dict(
        version=1,
        beacon_id=d.beacon_id().hex(),
        certificate_der=der.hex(),
        pulses=pulses
    )),
    encoding='utf-8'
)

Path('scratch/descriptor.bin').write_bytes(d.to_bytes())

a = BeaconAdapter(path, d, d.beacon_id(), 2066072)

for p in pulses:
    assert a(p['pulseIndex']) == bytes.fromhex(p['outputValue'])

print(
    'Verified all', len(pulses),
    'real RSA signatures, output hashes, and',
    len(pulses)-1,
    'adjacent links/precommitments.'
)

print(
    'descriptor bytes', len(d.to_bytes()),
    'beacon_id', d.beacon_id().hex()
)

print(
    'first', pulses[0]['pulseIndex'],
    pulses[0]['timeStamp'], a(2066072).hex()
)

print(
    'last ', pulses[-1]['pulseIndex'],
    pulses[-1]['timeStamp'], a(2066091).hex()
)
PY


Actual execution output:
Verified all 20 real RSA signatures, output hashes, and 19 adjacent links/precommitments.
descriptor bytes 610 beacon_id ae2fc7e88420a17f75bb9dc7a6ae5312ce8409b2816600bae536317ae6a7953b
first 2066072 2026-12-16T13:10:00.000Z 3f81638c500bb0709ad00e0d00e4180d8fbdf50ddd3428bc5c6336502fbd3f16ee6f4ac606c6a523822e6fa37c443c5d37ccc704a1c80073e72b95e2fa6a59fa
last  2066091 2026-12-16T13:29:00.000Z 457778a0a4f69d4e5f114bd1c0638f4973c54bad4e2f30e219b926391524807e6149fb6eaecb304b6beca64f066d1058eea5b1a183c74846884deee8db819491


The fixture construction above is for historical testing. It is not a production trust-root authorization procedure. For registration, the descriptor must first be independently approved, rather than establishing trust from whichever certificate happens to be downloaded.
3D. Field-by-field checks applied to the real fixture
Field or property	Check	Result
version	Exactly 2.0	20/20
cipherSuite	Exactly 0	20/20
period	Exactly 60000 ms	20/20
chainIndex	Exactly 2	20/20
pulseIndex	Valid unsigned integer and correct identity	20/20
uri	Correct chain and pulse index	20/20
certificateId	Matches pinned certificate fingerprint	20/20
timeStamp	Valid UTC minute and approved time window	20/20
localRandomValue	Exactly 64 decoded bytes	20/20
External fields	Correct lengths and all-zero normal profile	20/20
Historical references	Five ordered, correctly framed values	20/20
signatureValue	Strict RSA-SHA512 verification	20/20
outputValue	Independently recomputed SHA-512	20/20
statusCode	Normal operation only	20/20
Consecutive timestamps	Exactly 60 seconds apart	19/19
Previous output linkage	Matches preceding authenticated output	19/19
Precommitment linkage	Matches hash of next local randomness	19/19
Historical references outside fixture	Full historical reconstruction	Not established
X.509 certification path	Independent certificate identity validation	Not performed
Actual public release ordering	Independent publication evidence	Not established
The genuine randomness outputs are not replaced by synthetic strings at any stage of the historical test.
Execution report
Repository retrieval
I downloaded the requested files directly from the pinned raw GitHub URLs using curl:
C=e6eb3a399081f2c9f30ebf802cd80104d7880207
base=https://raw.githubusercontent.com/ChapmIndustries/simulation-theory/$C

for f in \
  runs/2026-12-16_qblock_chain5_review_fixes.md \
  docs/contracts/CONTRACT_QuantumBlock_v0.6.md \
  src/simtheory/quantum/qblock_chain5.py \
  src/simtheory/crypto/ed25519.py
do
  mkdir -p "$(dirname "$f")"
  curl -fsSL "$base/$f" -o "$f" || true
done


The first three files were downloaded successfully. The optional Ed25519 path returned:
curl: (22) The requested URL returned error: 404


I then downloaded the pinned chain dependencies needed for actual test execution:
src/simtheory/ledger.py
src/simtheory/quantum/qblock.py
src/simtheory/__init__.py
src/simtheory/quantum/__init__.py
src/simtheory/contracts/__init__.py
src/simtheory/contracts/lattice_gas.py
src/simtheory/contracts/schwinger.py
pyproject.toml


No simulated implementation of the chain 5 exception classes or ledger hash function was substituted.
Independent cryptographic cross-check
I constructed the signature message for real pulse 2066091 and tested it against OpenSSL.

The 2019 draft's eight-byte framing failed:
output recomputed False
Verification failure


The deployed four-byte framing produced this actual output:
807 raw sig True prefixed sig False
Verified OK


The executed verification command was:
openssl dgst \
  -sha512 \
  -verify scratch/key.pem \
  -signature scratch/sig.bin \
  scratch/z.bin


This was an independent cryptographic cross-check of the deployed message encoding.

For the certificate itself, executing:
openssl x509 -in scratch/cert.pem -outform DER | sha512sum


produced:
5b6386e6ac8a993bac8d99d6549deda44af82f2fa4a0e9c0025b6474ab0cbfcab67bfff264fda41aac003b0c9ee7fb77d2938dc0f286fb73cc8fa79864ec0c18  -


This matches the certificate identifier embedded in the 20 real pulses.
Automated tests and static analysis
Execution environment: Python 3.12.16. The implementation targets Python 3.11 or newer.

The final commands executed were:
python -m pytest -q tests/test_qblock_beacon.py

python -m ruff check \
  src/simtheory/quantum/qblock_beacon.py \
  tests/test_qblock_beacon.py

MYPYPATH=src python -m mypy --strict \
  src/simtheory/quantum/qblock_beacon.py \
  tests/test_qblock_beacon.py


Actual final output:
..................                                                       [100%]
=============================== warnings summary ===============================
../../../opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14
  /opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages/anyio/pytest_plugin.py:14: PytestRemovedIn10Warning: _pytest.python.CallSpec2 has been renamed to CallSpec.
  The CallSpec2 alias will be removed in pytest 10.
  Update imports to use CallSpec instead.
  See https://docs.pytest.org/en/stable/deprecations.html#callspec2-renamed
    from _pytest.python import CallSpec2

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
18 passed, 1 warning in 2.47s
All checks passed!
Success: no issues found in 2 source files


The warning originated in an installed pytest plugin, not the beacon adapter.

The first Ruff run identified two deprecated import styles. These were corrected before the final passing run. No static-analysis errors were suppressed.
Verification scope
Completed
Read the pinned brief and applicable contract sections.

Research NIST and drand protocols.

Verify real 4096-bit RSA pulse signatures.

Verify consecutive pulse linkage and precommitment.

Exercise authenticated conflict detection.

Exercise actual chain 5 rejection mapping.

Pass 18 automated tests, Ruff and strict mypy.

Remaining requirements
Independent certificate and descriptor approval.

Registered publication-order authentication.

Full cross-language golden artifact and independent verifier.

Independent archive conflict monitoring.

Prospectively registered quantum hardware execution.


I did not run the entire repository-wide test suite, a mutation-testing campaign against this new adapter, a BLS verifier, or a quantum hardware experiment.
Final assessment for Chris and Claude
This assignment establishes something materially stronger than the previous unauthenticated beacon table:

Chain 5 can now consume real, cryptographically authenticated public randomness through its existing callback interface, with offline verification and no additional Python runtime dependencies.

The principal design decisions I made were choosing NIST over drand for this initial implementation, deliberately refusing certificate rotation within a registration, and adopting a conservative normal-operation-only profile. Those decisions favor reproducibility and verifiability over continuous availability.

The outstanding scientific requirement is to combine this adapter with independently authenticated prospective registration. Until then, the project has demonstrated authentic historical randomness and deterministic replay, but has not demonstrated that a real quantum experiment was committed before its selecting randomness became available.

That should be the next experiment.
