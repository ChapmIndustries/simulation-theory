"""Build and run the Go qblock5 verifier against the golden file.

Skips cleanly when Go is not installed.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GO_DIR = ROOT / "impl" / "go" / "qblock5"
GOLDEN = ROOT / "experiments" / "golden" / "qblock_chain5_golden.json"


def main() -> None:
    try:
        subprocess.run(["go", "version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Go not installed, skipping")
        return
    subprocess.run(["go", "vet", "./..."], cwd=GO_DIR, check=True)
    subprocess.run(["go", "test", "./..."], cwd=GO_DIR, check=True)
    result = subprocess.run(
        ["go", "run", ".", "verify", str(GOLDEN)],
        cwd=GO_DIR,
        check=True,
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    if "OK " not in result.stdout:
        sys.exit(1)


if __name__ == "__main__":
    main()
