# ED | Comparison after the independent freeze

**PASS for the published numerical result. Hold full hardware sign-off.**
No discrepancy with the published verifier transcript was found. That
agreement covers the local scoring of the submitted packet. It does
not establish operator compliance or provider origin.

I hashed the written assessment before comparison. The two reader
runs produced the same 10,903 stdout bytes and empty stderr. A separate
NumPy recount and unsorted numerical check agreed. I then hashed the
independent manifest at 05:43:01 UTC on 27 December 2026, before opening
the published note. The hash is a local record of this sequence.

| Artifact | SHA-256 |
|---|---|
| ED protocol | 228b2f9af73cb4c50b0b4e3e230016bc27aee586da189fc7b2d69defa1d713de |
| ED reader | 58c8ed2cf33dfaddebacb5efd27a6a4a4866363a621a7f38bb6179193d945ebd |
| Independent assessment | 592265c6932234552dbdda91d29e781c5e6de064544e8bd5cda5bb56e2edfb3b |
| Reader stdout, both runs | c32b4bb2db7d9080bb2d045c268f3b525bd79906bf70019ab23bad5f2c184aa3 |
| Independent manifest | 5e3211feb944e1380808d205517512f08cb1e2c6818e0a73ae5bce7b890754ca |
| Published result note | 1eb1095f09b9bdf0ed8219c5ea42c1ae21c8f5b093773855fb8df5afe431cd5a |

I compared the frozen reader output directly with the recorded transcript
in runs/2026-12-27_WE-AB-1_ibm_fez.md. I did not open or invoke either
restricted implementation. All five ordered count pairs, all nine exact
T, U, B fractions, the three case decisions, the signed contrast, PPP and
the overall PASS agree. The published backend, job, reported 13 s, full
intent hash and unverified attribution also agree. The published narrative
identifies the zero reading as earlier. Independent timing is still missing.

## Four documentation and release findings

1. **Separate approval is not demonstrated.** The plan requires Chris's
   separate typed approval for this commit and budget, plus a witness.
   The note reports that Claude typed the approvals at Chris's request
   under standing permission. The log records a driver typing them.
   This differs from the literal procedure. No separate, independently
   attributable approval by Chris or contemporaneous witness archive
   appears in the packet. Obtain those records or document the deviation.
   This finding says nothing about what Chris may have authorized elsewhere.
   A later acknowledgment cannot establish the time of an earlier approval.
2. **The contrast forecast was a lower threshold.** The registration says
   above 0.84. The note describes about 0.84 as a noise-model expectation.
   Use “0.942993 exceeded the forecast threshold of 0.84.” The registration
   supplies no live point forecast of 0.84. No extra gate is warranted.
3. **The archived log has a checksum.** The first SHA256SUMS line hashes
   WE-AB-1_live_log.txt and matches its bytes. The note says the log is
   not hash-pinned. Distinguish a retrospective checksum of the redacted
   file from an external pin of the original. The latter is absent.
4. **Check the offline verification time.** The note labels the cloud
   check 00:10 ET on 27 December. The identical note bytes were already
   in commit 2c5b614a2ea7b5791bc1b7362a2a19614754e451 with a Git time of
   05:05:59 UTC, or 00:05:59 ET. The displayed times differ by 241 s
   if 00:10 means 00:10:00. Rounding, a manual label or clock skew could
   explain this. Check the original execution log. Git time is self-reported
   and cannot settle actual event order.

The four documentation FAIL lines in the comparison capture describe
these findings. They are separate from the exact verifier comparison.
The note's one sub-job, no resubmission and 277 s remaining out of 600 s
need a provider ledger and account history. One execution span and a
13 s local charge do not prove them. A provider read cannot by itself
substitute for a witness or authorization record.

The one-page note addresses the result's physical scope. All local files
are review material. No job was submitted, no credentials were read and
no existing registration or transcript was edited.

## Software checks

PASS. All 26 targeted tests passed. The only warning came from an
installed pytest plugin using a deprecated pytest name. The tests
exercise malformed packets, resealed edits, a count-preserving raw
swap, thresholds, the order statistic and a second decoder. Ruff
checks and formatting checks passed for the reader and tests.

PASS for preservation of each historical transcript. I ran XB-3, XB-4,
XB-5, XB-6, XB-7 and DB at the pinned checkout and compared their stdout
directly with the six original run-note captures and registered hashes.
Each matched byte for byte, with exit 0 and empty stderr. XB-7 retains
its original failed conjunction. Its exact replay is a regression pass.
The historical science failure remains in the attached output.
