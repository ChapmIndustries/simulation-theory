"""Runs the partial Go chain 5 verifier (tips, successor function, envelope rejects) when Go is available."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GO_DIR = ROOT / "impl" / "go" / "qblock5"
GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain5_golden.json"


class TestQBlock5Go(unittest.TestCase):
    def test_build_and_run(self):
        try:
            subprocess.run(["go", "version"], check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.skipTest("Go not installed")
        subprocess.run(["go", "test", "./..."], cwd=GO_DIR, check=True)
        result = subprocess.run(
            ["go", "run", ".", "verify", str(GOLDEN)],
            cwd=GO_DIR,
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("OK ", result.stdout)
        # The Go program decides 21 of the 30 golden rejects by itself. The other
        # nine need the embedded quantum record, sidecar and verdict checks, which
        # it does not implement yet; it must say so and not count them.
        self.assertIn("OK 112 checks", result.stdout)
        self.assertIn("NOT COVERED 9 rejects", result.stdout)


if __name__ == "__main__":
    unittest.main()
