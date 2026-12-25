"""Exercise the hardware provenance check in disposable Git checkouts, without Qiskit or IBM."""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from simtheory.quantum import hardware as hw

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="requires git")
MODULE = "src/simtheory/quantum/hardware.py"


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", *args], cwd=root, env=env, check=True, capture_output=True, text=True).stdout.strip()


def commit_tree(root):
    git(root, "init", "-q")
    git(root, "add", "-f", ".")
    git(root, "-c", "user.name=Fixture", "-c", "user.email=test@example.org", "-c", "commit.gpgSign=false",
        "-c", "core.hooksPath=.no-hooks", "commit", "-qm", "fixture")
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    for name in ("qiskit", "qiskit_aer", "qiskit_ibm_runtime"):
        monkeypatch.setitem(sys.modules, name, SimpleNamespace(__version__="test"))
    root = tmp_path / "project with long name"
    (root / MODULE).parent.mkdir(parents=True)
    shutil.copyfile(hw.__file__, root / MODULE)
    (root / "experiments").mkdir()
    (root / "experiments/run.py").write_text("# experiment\n")
    head = commit_tree(root)
    monkeypatch.setattr(hw, "__file__", str(root / MODULE))
    monkeypatch.chdir(root)
    return root, head


@pytest.fixture
def windows_checkout(checkout, monkeypatch):
    if os.name != "nt":
        # Keep real POSIX paths and Git, select Windows index parsing only.
        monkeypatch.setattr(hw, "os", SimpleNamespace(**(vars(os) | {"name": "nt"})))
    return checkout


def short_path(path):
    # On a volume without 8.3 names Windows may return the long spelling unchanged.
    import ctypes

    buf = ctypes.create_unicode_buffer(32768)
    size = ctypes.windll.kernel32.GetShortPathNameW(str(path), buf, len(buf))
    if not 0 < size < len(buf):
        pytest.fail(f"cannot obtain Windows path for {path}")
    return Path(buf.value)


@pytest.mark.parametrize("variant", ["top", "index", "both"])
def test_git_path_spellings_preserve_clean_and_dirty(windows_checkout, monkeypatch, variant):
    root, head = windows_checkout
    top = str(root / "src" / "..")  # same directory, different spelling even without 8.3
    entry = MODULE.replace("/", "\\")
    if os.name == "nt":
        alias = short_path(root / MODULE)
        entry = str(Path(*alias.parts[-4:]))
        if variant == "both":
            top = str(alias.parents[3])
            monkeypatch.setattr(hw, "__file__", str(alias))
        top = top[0].swapcase() + top[1:]  # drive letter
    elif variant == "both":
        # Model one DOS directory alias at the filesystem boundary. All stat,
        # resolution and Git operations still use the real temporary checkout.
        short = root / "src/SIMTHE~1"
        long = root / "src/simtheory"
        native = Path.__fspath__
        monkeypatch.setattr(Path, "__fspath__", lambda p: native(long if p == short else p))
        entry = r"src\SIMTHE~1\quantum\hardware.py"
    run = subprocess.run

    def respell(cmd, **kwargs):
        result = run(cmd, **kwargs)
        if cmd[1] == "rev-parse" and variant != "index":
            result.stdout = top + "\n" + result.stdout.split("\n", 1)[1]
        if cmd[1] == "ls-files" and variant != "top":
            result.stdout = result.stdout.replace(MODULE, entry)
        return result

    monkeypatch.setattr(subprocess, "run", respell)
    assert hw.software_info()["repo_commit"] == head
    (root / "experiments/run.py").write_text("# changed\n")
    assert hw.software_info()["repo_commit"] == head + "+dirty"
    git(root, "update-index", "--assume-unchanged", MODULE)
    assert hw.software_info()["repo_commit"] == ""


@pytest.mark.parametrize("entry", [
    r"h src\simtheory\quantum\hardware.py",
    r"H src\other\quantum\hardware.py",
    r"H src\..\src\simtheory\quantum\hardware.py",
    r"H src\simtheory\quantum\twin.py",
], ids=["hidden", "other-directory", "traversal", "hard-link"])
def test_similar_or_hidden_index_entry_cannot_authorize(windows_checkout, monkeypatch, entry):
    root, _ = windows_checkout
    if entry.endswith("twin.py"):
        (root / MODULE).with_name("twin.py").hardlink_to(root / MODULE)
    run = subprocess.run

    def substitute(cmd, **kwargs):
        result = run(cmd, **kwargs)
        if cmd[1] == "ls-files":
            result.stdout = result.stdout.replace(f"H {MODULE}", entry)
        return result

    monkeypatch.setattr(subprocess, "run", substitute)
    assert hw.software_info()["repo_commit"] == ""


@pytest.mark.parametrize("path", [MODULE, "experiments/run.py"])
def test_nested_cwd_cannot_hide_dirty_sources(checkout, monkeypatch, path):
    root, head = checkout
    monkeypatch.chdir(root / "src")
    assert hw.software_info()["repo_commit"] == head
    (root / path).write_text("# changed\n")
    assert hw.software_info()["repo_commit"] == head + "+dirty"


def test_unrelated_checkout_cannot_supply_commit(checkout, tmp_path, monkeypatch):
    root, head = checkout
    other = tmp_path / "caller"
    other.mkdir()
    (other / "file").write_text("unrelated")
    assert commit_tree(other) != head
    monkeypatch.chdir(other)
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    assert hw.software_info()["repo_commit"] == head
    (root / "experiments/new.py").touch()
    assert hw.software_info()["repo_commit"] == head + "+dirty"


def test_archive_inside_another_repo_is_unversioned(checkout, monkeypatch):
    root, _ = checkout
    extracted = root / "download" / MODULE
    extracted.parent.mkdir(parents=True)
    shutil.copyfile(root / MODULE, extracted)
    monkeypatch.setattr(hw, "__file__", str(extracted))
    assert hw.software_info()["repo_commit"] == ""


@pytest.mark.parametrize("command", ["rev-parse", "ls-files", "status"])
def test_git_error_rejects_even_plausible_stdout(checkout, monkeypatch, command):
    run = subprocess.run

    def fail(cmd, **kwargs):
        result = run(cmd, **kwargs)
        if cmd[1] == command:
            result.returncode = 128
        return result

    monkeypatch.setattr(subprocess, "run", fail)
    assert hw.software_info()["repo_commit"] == ""


@pytest.mark.parametrize("bad_head", ["z" * 40, "1" * 40], ids=["malformed", "changed"])
def test_invalid_or_changing_head(checkout, monkeypatch, bad_head):
    _, head = checkout
    run = subprocess.run

    def substitute(cmd, **kwargs):
        result = run(cmd, **kwargs)
        if cmd[1] == "rev-parse":
            result.stdout = result.stdout.replace(head, bad_head)
        return result

    monkeypatch.setattr(subprocess, "run", substitute)
    assert hw.software_info()["repo_commit"] == ""


def test_hidden_index_changes_are_not_clean(checkout):
    root, _ = checkout
    git(root, "update-index", "--assume-unchanged", MODULE)
    (root / MODULE).write_text("# hidden change\n")
    assert not git(root, "status", "--porcelain")
    assert hw.software_info()["repo_commit"] == ""
