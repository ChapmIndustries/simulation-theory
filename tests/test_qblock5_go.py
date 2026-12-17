"""Runs the Go chain 5 verifier when Go is available."""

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
        self.assertIn("OK 126 checks", result.stdout)
        self.assertNotIn("NOT COVERED", result.stdout)


if __name__ == "__main__":
    unittest.main()
