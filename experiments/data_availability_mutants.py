"""Run one isolated, compile-checked MC mutant. A killed edit exits 1."""

import difflib
import hashlib
import sys
from pathlib import Path

import pytest

from simtheory import data_availability as da

# Test names are relative to tests/test_data_availability.py.
EDITS = (
    ("unseen_erasure_blocks_valid_transition", "image = pin(offer, slab)", "image = slab"),
    ("backup_preserves_all_bytes_and_deadline", "return None if other in missing else other", "return None"),
    ("challenged_erasure_even_with_bulk_copy", "if not check(offer, request, response):", "if False:"),
    ("bad_light_path_cannot_be_retried", "active, self._active = self._active, None", "active = self._active"),
    ("unbound_and_malformed_queries", 'magic != b"MCQ1" or key != offer.key()', 'magic != b"MCQ1"'),
    ("bad_header_spends_slot_before_draw", "self._used = True\n        offer = decode(self.head, wire)",
     "offer = decode(self.head, wire)\n        self._used = True"),
    ("packet_tampering_and_wrong_position", "if value != offer.root:", "if False:"),
    ("publication_inconsistent_with_child", "if spot.Tree(world).root != child.root:", "if False:"),
    ("codeword_and_lc_roots_both_required", "if _layers(offer.child, slab * 2)[-1][0] != offer.root:", "if False:"),
    ("failed_lc_sample_clears_custody", "del self._held[offer.child]", "pass"),
    ("valid_data_wrong_physics_rejected_at_maturity", "self._held.clear()", "pass"),
    ("watcher_can_post_at_deadline_and_preserve_prefix", "for entry in previous[-dropped:]:",
     "for entry in previous[-1:]:"),
    ("no_answer_or_late_data", "if active is None:\n            return False",
     "if active is None:\n            return True"),
    ("loss_of_local_custody_stops_promotion", 'raise RuntimeError("lost custody, stop before replay")',
     'return "waiting"'),
    ("independent_repetition_tree", "link + u32(i) + chunk", "link + u32(0) + chunk"),
    ("backup_preserves_all_bytes_and_deadline", "lc.Window(checkpoint, width, k, draw=draw)",
     "lc.Window(checkpoint, 1, k, draw=draw)"),
)


def main(n):
    if not 1 <= n <= len(EDITS):
        raise ValueError("no such mutant")
    test, old, new = EDITS[n-1]
    path = Path(da.__file__)
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise ValueError("ambiguous or stale edit")
    changed = source.replace(old, new)
    code = compile(changed, f"<MC {n}>", "exec")
    name = "src/simtheory/data_availability.py"
    print("MC", n, "compiled SHA-256", hashlib.sha256(changed.encode()).hexdigest())
    print("".join(difflib.unified_diff(source.splitlines(True), changed.splitlines(True),
                                       "a/"+name, "b/"+name)), end="", flush=True)
    exec(code, vars(da))
    node = "tests/test_data_availability.py::test_" + test
    return pytest.main(["-q", "--color=no", "--tb=short", "-p", "no:cacheprovider", node])


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1])))
