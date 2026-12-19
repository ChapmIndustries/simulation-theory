# IBM read-only rehearsal v0.1

Use one existing, completed, non-private Sampler V2 job with one scalar PUB.
Two operators must supply distinct IAM bearer tokens for independent identities
in the same IBM account, each authorised for the same instance. Obtain them
separately. Never put tokens or API keys in arguments, fixtures or reports.
Different tokens cannot establish different principals.

## Declaration and invocation

Freeze the job ID, expected backend, shots, register, width in bits (1..4096),
inclusive UTC window and authorised instance CRN digest before collection.
Hash the exact ASCII Service-CRN without a newline, independently of the live
environment. Use lowercase SHA-256 hex. Use Python 3.11+ with src on PYTHONPATH
or the package installed, from the repository root.

    python -m experiments.ibm_readonly_rehearsal --offline capture --out replay \
        --job j1 --backend ibm_test --shots 64 --register c --width 9 \
        --start 2026-12-19T10:00:00Z --end 2026-12-19T10:00:02Z \
        --crn-sha256 "$EXPECTED_CRN_SHA256"

For acquisition replace `--offline capture --out replay` with
`--live --out capture`. Set IBM_TOKEN_A, IBM_TOKEN_B and IBM_CRN privately.
Keep the output directory private. It must be new. Exit 0 means PASS, 1 means
REFUSE, 2 indicates invocation or output failure. An incomplete directory
without a passing verdict is never evidence of success.

## Transport

Use https://quantum.cloud.ibm.com/api/v1 or, with --eu,
https://eu-de.quantum.cloud.ibm.com/api/v1. Append each path once.
For each row read A then B. No redirects, polling or retries.

    GET /jobs/{job}
    GET /jobs/{job}/metrics
    GET /backends/{backend}/properties
    GET /jobs/{job}/results

    Authorization: Bearer <identity token>
    Service-CRN: <authorised instance>
    IBM-API-Version: 2026-04-15
    Accept: application/json
    Accept-Encoding: identity

Require HTTPS 200 and absent or identity content encoding. Both preflights
must succeed before the first results read. Require explicit private=false.
Even an omitted flag stops this conservative rehearsal. Never infer privacy
from successful access. A one-time read can destroy the only copy.

## Evidence and decision

For X in A,B save job_X.raw.json, metrics_X.raw.json, properties_X.raw.json
and results_X.raw.json as received after HTTP framing. Save crn_X.sha256 as
64 ASCII bytes without newline from the request CRN. Offline reads those ten
files only as evidence. Exclusive writes, flush and fsync apply in both modes.
verdict.json records mode, plan when validated, file hashes and outcome.
On early refusal preserve acquired evidence and stop.

Hash each raw body before parsing. Separately hash the entire parsed JSON
object using Python json.dumps with sort_keys=True, separators=(",", ":"),
ensure_ascii=True and allow_nan=False, encoded as ASCII. Reject duplicate
keys at every level. This is Python JSON numeric semantics, not JCS.
Preserve array order. Hash each sparse histogram with the same encoding,
using fixed-width binary strings as keys and positive integer counts.

Require the declared job, sampler program, backend and CRN digest on each
side. Check any configured CRN echo and any properties backend_name.
Require Completed (REST) or DONE in every supplied job status or state.status,
with at least one present. Require metrics.timestamps created <= running <=
finished within the window. Job created, if present, must agree. Use UTC
seconds with optional 1..9 fractional digits and Z or +00:00.

UNCONFIRMED profile defaults are in Keys. Freeze overrides as a JSON object
passed via --keys FILE in both modes. For example {"packed":"bytes"} changes
the packed field name. The job program.id value defaults to sampler.
Optional service_crn and single_read fields are hypotheses. A positive or
ambiguous single-read flag vetoes access. Do not guess new encodings.

The two candidate shapes under results[0].data.<register> are num_bits plus
either samples or array. Require exactly one register and exactly shots rows.
Each row encodes ceil(width/8) bytes, most significant byte first, with zero
high padding. Require lowercase 0x plus exactly two lowercase hex digits per
byte, or a list of that many integers 0..255. Reject booleans, mixed shapes,
surplus fields in the register and unsupported wrappers.

PASS requires all checks and equal reconstructed counts and canonical results
hashes. Check counts first so a changed bin reports HISTOGRAM. Reordered shots
with unchanged counts fail CANONICAL. Formatting drift alone can pass with
raw_equal=false. Metadata outside results is checked as above and hashed,
without requiring identical snapshots.

## Refusal codes

- PRIVATE, STATUS, JOB, BACKEND, CRN, WINDOW identify preflight failures.
- REGISTER covers PUB count and register set. BITS covers declared width.
- SHOTS covers row count. SAMPLE covers malformed or noncanonical words.
- HISTOGRAM and CANONICAL distinguish count drift from other results drift.
- JSON covers invalid objects. MISSING covers incomplete comparison bundles.
- PLAN covers bad declarations. TOKEN covers missing, invalid or reused tokens.
- HTTP covers status or encoding. IO covers file, connection or option errors.

## Limits

There is no IBM signature over these measurement bytes in this protocol.
No hardware execution, circuit identity, calibration at execution, independent
custody, cross-account access or QRG6-HW admission is proved. Properties are
a retrieval-time snapshot. CRN sidecars are local records. A copied pair can
pass. Confirm the wire profile against a safe capture before relying on it.

REST reference https://quantum.cloud.ibm.com/docs/en/api/qiskit-runtime-rest/tags/jobs
