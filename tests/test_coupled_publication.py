"""YC-1 published byte fixtures. Keep slow end-to-end replay in the standalone runner."""

from hashlib import sha256
from pathlib import Path

import pytest

from experiments import coupled_ledger_chain as run
from simtheory import coupled_ledger as CL
from simtheory import ledger as L
from simtheory.verify_tool import format_block

DATA = Path(__file__).resolve().parents[1] / "runs/2026-12-26_coupled_ledger"
# Post-run regression fixture, separate from the predicted state roots.
STDOUT = "bd3ea06ebc643b6852b794458402e0ef98474c4b6076f9bb0cab3cec0edbd5f4"


@pytest.mark.parametrize("name,n,target", run.targets())
def test_published_bytes(name, n, target):
    out = (DATA / "stdout.txt").read_bytes()
    assert sha256(out).hexdigest() == STDOUT
    data = bytes.fromhex((DATA / (name + ".hex")).read_text(encoding="ascii"))
    stream = (DATA / (name + ".chain")).read_bytes()
    initial = run.initial(name)
    assert CL.genesis_bytes(initial) == data
    anchor = initial.state_root()
    assert CL.read_genesis(data, anchor) == initial
    header = CL.genesis(initial)
    lines = stream.decode("ascii").splitlines()
    assert len(lines) == n + 1 and lines[0] == format_block(header)
    # Independently traverse every header link without rerunning the dynamics.
    for height, line in enumerate(lines[1:], 1):
        root = bytes.fromhex(line.split(" ")[2])
        header = L.Block(header.hash(), height, header.ruleset, root, 0, (0, 0), (0, 0))
        assert format_block(header) == line
    assert header.state_root.hex() == target
    evidence = (
        f"{name} law={header.ruleset:#x} genesis={anchor.hex()}\n"
        f"ok {n} tip={target} hash={header.hash().hex()}\n"
        f"sha256 bin={sha256(data).hexdigest()} chain={sha256(stream).hexdigest()}\n"
    )
    assert evidence.encode("ascii") in out
