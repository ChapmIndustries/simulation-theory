# Brief BI (ChatGPT): JavaScript verify tool that passes the 510 tampered-chain cases | 2026-12-20a

Why: the roadmap's last open item for the validation suite is "browser JavaScript verification". Python,
C and Go verify tools pass all 510 cases of tests/golden/tampered_chains_v0_1.json; the JavaScript ledger
(viewer/stledger.js, the code the browser explorer runs) matches the golden vectors but has no verify tool.

Inputs, all at COMMIT (given in the chat message), read from raw.githubusercontent.com:
- docs/SPEC_CORE_LEDGER.md (section 10 Conformance: the verify-tool interface, verdicts, exit codes)
- src/simtheory/verify_tool.py (the Python reference tool: arguments, stdin format, verdict lines)
- impl/c/ and impl/go/ (the two other independent verify tools, for comparison only)
- impl/check_validator.py (the stand-alone checker: each case's args are appended to the command, bytes
  given on stdin, exit status and first stdout line compared)
- tests/golden/tampered_chains_v0_1.json (510 cases: 508 `--verify`, 1 `--forced`, 1 bare-seed case)
- viewer/stledger.js and viewer/check_golden.js (how the JS ledger is loaded and exercised under node)

Deliverable, complete files, each in one fenced block after a `FILE: path` line, with SHA-256 (say whether
with trailing newline):
1. viewer/stledger_verify.js: a node CLI (no npm dependencies, node 20+) that behaves exactly like
   `python -m simtheory.verify_tool` for every argument form in the 510 cases. Reuse stledger.js
   functions; do not copy the Python logic line by line where stledger.js already has it. Any new ledger
   logic it needs must go in stledger.js itself (so the browser gets it too), as a minimal diff: give the
   COMPLETE new viewer/stledger.js if you change it, and keep check_golden.js passing.
2. tests/test_js_verify_tool.py: pytest that skips only if `node` is missing, then runs
   `python impl/check_validator.py tests/golden/tampered_chains_v0_1.json node viewer/stledger_verify.js`
   and requires exit 0; plus at least 3 direct cases (one valid chain accepted, one tampered rejected with
   the right verdict, one usage error with the right exit code).
3. A one-line CI step for the existing job that runs check_validator against the JS tool (give the YAML
   lines and say after which existing step they go).

Acceptance (Claude will run these here): all 510 cases pass; node viewer/check_golden.js tests/golden still
passes; ruff passes on the test; no change to any Python, C or Go file; the tool reads only stdin and its
arguments. If your sandbox has node, run the checker yourself and paste its last lines; if not, say so.
Do not save to Drive, do not invent results, do not edit the 510-case file.
