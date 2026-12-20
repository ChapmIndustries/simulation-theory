# handoff/: the agent relay's working records

This folder holds what passes between the agents: briefs sent to ChatGPT, Grok and Gemini (`briefs/`), their
replies pasted as received (`raw/`, `reviews/`, `research/`), and patches and drafts awaiting review. It is a
record of how work was asked for and checked, not code.

- Nothing here is imported, tested or linted. The live code is `src/`, `tests/`, `experiments/`, `impl/` and
  `viewer/`; the live documents are `docs/` and `runs/`.
- Code an agent delivers is pasted here **as text** (`.py.txt`, `.go.txt`, ...), so a search for source files
  never finds a stale copy. Once checked, it is landed in the live tree and the copy here stays as provenance.
  `tests/test_docs_match.py` checks that no file here has a source-code extension.
- Retired live code is listed in `docs/ARCHIVE.md`, not here.
