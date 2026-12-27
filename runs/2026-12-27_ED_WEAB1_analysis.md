# ED | Independent assessment before the published comparison

**PASS for the local science decision. Provider origin unverified.** The
saved readings agree shot by shot. They show the switch and meet the
registered tolerance on the one-arm control. This reanalysis adds zero
hardware trials. It cannot certify the launch, attribution or final bill.

## Independence and scope

The ED brief at 7fcc130395492df4e80366ae3f8d29a83b3130f1 identifies
9adeaa0a17b1d5ea05676b248ac9ef6a8f6e7bc0 as the data snapshot.
I checked out that commit. After the local certificate-chain check failed,
I used a one-command Git TLS verification override for the public clone.
I checked the exact commit, ran Git's object check, and compared both
the plan and checksum index byte for byte with independent retrievals
through the GitHub connector. Neither route authenticates IBM data.

I recorded the ED protocol hash before opening the counts. Only the common
random-draw specification in record_engine.py was consulted to disambiguate
the integer mapping and counter. The reader imports no project modules,
Qiskit or NumPy. I did see the stored row fields during schema inspection
and a commit subject announcing PPP. This was an independent implementation,
not a blind prediction. Neither restricted module nor the published result
note was opened for this analysis. No credentials or provider calls were used.

## Does the packet describe the registered circuits?

The ten entries in SHA256SUMS cover the complete payload. The extra
SHA-256 pin on that index identifies this snapshot. The brief abbreviates
the intent hash. I expanded it using this snapshot's index and checked
the actual bytes against that full value, the receipt and the log.
The full value is fd7ab73a229fbd1ec3dce74d73bf35ad9aa61634e8386e036bacbfad2b0314ad.
This gives internal consistency, not an independently witnessed pre-job pin.

The intent stores names, native_sha256 and a common shot count. The actual
texts are job.json return.rows[i].qasm3. Each string including its final LF
reproduces the frozen hash. I checked the one-bit register, gate order,
angles, barriers, wire, final measurement and depths 8, 9, 11, 1, 2.
The logical and native amplitudes give the five ideal zero probabilities
1, 0, 1/2, 1, 0. Both manifest reconstructions give
67b40681ee452afdaf9eddd587fdca05330f450551b1252cd9afc0e6bc32982c.
This does not rerun the historical compiler or certify its round trips.

Among the two recorded revision-2 queues Fez has zero pending and Kingston
has one. The local choice is ibm_fez, physical qubit 0. The calibration
hash and embedded source, software and option declarations agree with
the recorded plan. Source 90a0dfe61d47e8d31225123b31b226ca23bab987 is an
ancestor of the data snapshot and contains the same registration bytes.
The plan's earlier base, this launch source and the review snapshot serve
different purposes. A local Git history alone cannot date public review.

## Recount and rule

Both read directories hold the same five ordered arrays. For each, decode
base64, inflate one zlib stream, read the NPY header and require exactly
8192 one-byte values in {0,1}. Compare every bit with the same-position
job row before accepting the row label. Both independent loads give the
following 40,960 shots. The control values do not enter the score.

| Entry | n0 | n1 | Ideal zeros | T | U | B | Passing n0 inclusive | Decision |
|---|---:|---:|---:|---:|---:|---:|---|---|
| X_0 | 8093 | 99 | 8192 | 99/8192 | 31/2048 | 1799/51200 | 7592–8192 | PASS |
| X_pi | 368 | 7824 | 0 | 23/512 | 13/256 | 453/6400 | 0–597 | PASS |
| single_0 | 4415 | 3777 | 4096 | 319/8192 | 221/4096 | 7573/102400 | 3546–4636 | PASS |
| all0 | 8121 | 71 | 8192 | — | — | — | complete only | PASS for completeness |
| all1 | 238 | 7954 | 0 | — | — | — | complete only | PASS for completeness |

Signed contrast is (8093 − 368)/8192 = 7725/8192 = 0.9429931640625,
above the 0.84 forecast. No extra contrast gate or readout correction.
The largest B is 0.073955078125. The one-arm result is 319 zeros above
the ideal. It meets a tolerance, which is different from proving fairness.

For each science case take the absolute zero-count error divided by 8192
as T. Use the same ideal for each resample. U is error rank 995 of 1000,
with 8192 draws each, seeds 20261226, 20261227 and 20261228. Only the top
13 bits of each SplitMix64 word are needed since 8192 equals 2^13. This
is the multiply-high mapping, with no reset between replicates. The exact
rule max(T,U) + 1/50 < 1/10 allows at most 655 shots of error in both T
and the ranked replicate. The observed-count screen alone gives intervals
7537–8192, 0–655 and 3441–4751. It would be too permissive on its own.

For any candidate count k, the resampled zeros equal the number of indices
strictly below k. Sort the indices within a replicate. If allowed counts
are L through H, the acceptable k start one above the Lth smallest index
and end at the (H+1)th smallest. Use endpoints 0 and 8192 when L=0 or
H=8192. Empty intervals contribute nothing. Sum interval coverage for
all 8193 candidates and require at least 995 votes plus the observed
screen. The table gives these full fixed-seed bands. A separate NumPy
check uses unsigned 64-bit counter arrays, unsorted threshold comparisons
and order selection. It checks the actual scores and both sides of each
attainable transition. These bands concern observed counts, not confidence
intervals for the underlying probability.

For independent identically distributed shots within each case the plan's
simultaneous sampling-error bound is 6 exp(−2 × 8192 × 0.02²) ≈ 0.00854986.
It does not measure the probability that these files are authentic or
protect against drift, correlated trials or selective reporting.

## Evidence gaps and the apparent usage conflict

* The log ends with INVALID usage pending, HOLD and exit 2. Both status
  records say DONE for dco937ss3rfc73bhjf80. read-dxvpfk60 reports zero
  seconds and read-unqs8joh reports 13. The final job record also gives 13.
  Treat zero as provisional in light of that log. The two raw byte streams
  are identical. No counts were selected by outcome or pooled. Neither
  usage file carries a timestamp or job ID. Directory names cannot prove
  read order. There is no separate recovery log in this payload.
* The estimate is 16.336 s, the configured maximum is 20 s, and the raw
  span is 14.442510 s between timezone-free timestamps. These measure
  different things. A 13 s usage report satisfies the local budget check.
  Obtain final provider accounting by job, including any sub-jobs, timing,
  billing instance and preflight balance. The log shows automatic instance
  selection. instance_sha256 alone cannot identify the account independently.
  A conflicting final charge or unreconciled usage would block acceptance.
* All five raw circuit_metadata objects are empty. The raw data identify
  positions, with no authenticated job, backend or circuit names. Retrieve
  the provider's ordered sampler inputs, shots, layout, options including
  default repetition, and unmodified ordered outputs independently. Match
  each against the hashes, bits, device, privacy and completion state.
  A different label assignment cannot be ruled out from raw bytes alone.
* Obtain account-wide job history to establish one attempt and no
  replacements, and a contemporaneous eligible inventory, operational
  status, revision, queues, wire availability and calibration. Neither
  attempt=1 nor two matching saved reads establishes those facts.
* The frozen plan grants no launch permission. The log explicitly says a
  driver typed the acknowledgments. It does not identify the authorizer
  or document an independent witness. Verify Chris's separate approval
  for this source and budget, the external publication time, witness copies
  of intent before submission and job ID on receipt, the fixed journal,
  clean build, actual package versions and audit records. These require
  operator and witness evidence in addition to provider records.

The initial hold and the final local science decision apply to different
evidence states. None of the external gaps is resolved by another local
hash. The result supports the compiled detector experiment only.
