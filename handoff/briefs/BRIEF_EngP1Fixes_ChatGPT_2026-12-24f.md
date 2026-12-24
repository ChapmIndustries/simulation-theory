# Brief RA (ChatGPT): fix the remaining engineering P1 findings from your own review QG

Repo ChapmIndustries/simulation-theory, branch claude/project-thread-8ucgwj (PR 106), commit e7d138419ba8d56097b517108cc0b8e0784ee2b2.
Your review is saved at handoff/reviews/REVIEW_EngRoadmap_QG_ChatGPT_2026-12-24.md. PR 106 already fixed A02
(retry 17/18/19), A04 (Schwinger snapshot overwrite only), A05, A07, A09, A10, A13, A14, A15, and A11 partly
(pinned, not hashed). Check those fixes first and say in one line each whether you accept them.

## Deliverable: complete files and tests for these findings
1. A01: experiments/fhp_tail_box.py: no authoritative verdict without a passed G1 audit over the exact seed set;
   missing G1 -> INCOMPLETE, failed G1 -> VOID. Follow experiments/fhp_tail_box3.py:476-482. Test with a small
   synthetic input (no long run).
2. A03: a per-registration attempt journal for experiments/schwinger_run.py that does not depend on --out:
   e.g. runs/quantum/.attempts/<registration id>.json acquired exclusively (os.open O_CREAT|O_EXCL), checked
   before any submission, with tests for a changed --out path and two concurrent launches (fake provider only).
3. A06: src/simtheory/quantum/hardware.py software_info(): anchor git to the package's own checkout root, check
   return codes, refuse ambiguous provenance; test from a nested working directory with a temporary repo.
4. A08: make the experiment imports that need qiskit lazy, or document and test both dependency sets, so
   Obtaining file:///home/user/simulation-theory
  Installing build dependencies: started
  Installing build dependencies: finished with status 'done'
  Checking if build backend supports build_editable: started
  Checking if build backend supports build_editable: finished with status 'done'
  Getting requirements to build editable: started
  Getting requirements to build editable: finished with status 'done'
  Preparing editable metadata (pyproject.toml): started
  Preparing editable metadata (pyproject.toml): finished with status 'done'
Requirement already satisfied: pytest>=8 in /usr/local/lib/python3.13/site-packages (from simtheory==0.0.1) (9.1.1)
Requirement already satisfied: numpy>=1.26 in /usr/local/lib/python3.13/site-packages (from simtheory==0.0.1) (2.5.3)
Requirement already satisfied: iniconfig>=1.0.1 in /usr/local/lib/python3.13/site-packages (from pytest>=8->simtheory==0.0.1) (2.3.0)
Requirement already satisfied: packaging>=22 in /usr/local/lib/python3.13/site-packages (from pytest>=8->simtheory==0.0.1) (26.3)
Requirement already satisfied: pluggy<2,>=1.5 in /usr/local/lib/python3.13/site-packages (from pytest>=8->simtheory==0.0.1) (1.6.0)
Requirement already satisfied: pygments>=2.7.2 in /usr/local/lib/python3.13/site-packages (from pytest>=8->simtheory==0.0.1) (2.21.0)
Checking if build backend supports build_editable: started
Checking if build backend supports build_editable: finished with status 'done'
Building wheels for collected packages: simtheory
  Building editable for simtheory (pyproject.toml): started
  Building editable for simtheory (pyproject.toml): finished with status 'done'
  Created wheel for simtheory: filename=simtheory-0.0.1-0.editable-py3-none-any.whl size=12275 sha256=5651bc74d90905fcccfc0290ca413a79668775d8f63c2b44f91649e8715e816c
  Stored in directory: /tmp/pip-ephem-wheel-cache-wgimo_fc/wheels/27/39/d9/43d21f5b2823b3377c5dea8b56a37290cce3c5a04045b0d553
Successfully built simtheory
Installing collected packages: simtheory
Successfully installed simtheory-0.0.1 followed by ============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0
rootdir: /home/user/simulation-theory
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.15.1
collected 1600 items / 10 errors / 7 skipped

==================================== ERRORS ====================================
_________________ ERROR collecting tests/test_ibm_readonly.py __________________
ImportError while importing test module '/home/user/simulation-theory/tests/test_ibm_readonly.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_ibm_readonly.py:9: in <module>
    from experiments import ibm_readonly_rehearsal as cli
E   ModuleNotFoundError: No module named 'experiments'
_____________ ERROR collecting tests/test_qblock_registration6.py ______________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qblock_registration6.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qblock_registration6.py:8: in <module>
    from experiments import qblock_registered_nist_demo as demo
E   ModuleNotFoundError: No module named 'experiments'
____________ ERROR collecting tests/test_qblock_registration6_hw.py ____________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qblock_registration6_hw.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qblock_registration6_hw.py:13: in <module>
    from experiments import qblock_registered_nist_demo as demo
E   ModuleNotFoundError: No module named 'experiments'
_________ ERROR collecting tests/test_qblock_registration6_mutants.py __________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qblock_registration6_mutants.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qblock_registration6_mutants.py:8: in <module>
    from test_qblock_registration6 import D, demo, fail, fixture, outcome, pulse, q, r
tests/test_qblock_registration6.py:8: in <module>
    from experiments import qblock_registered_nist_demo as demo
E   ModuleNotFoundError: No module named 'experiments'
_____________ ERROR collecting tests/test_qrg6_hw_attacks_grok.py ______________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qrg6_hw_attacks_grok.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qrg6_hw_attacks_grok.py:17: in <module>
    from tests.test_qblock_registration6_hw import (
E   ModuleNotFoundError: No module named 'tests'
____________ ERROR collecting tests/test_qrg6_hw_attacks_grok_r3.py ____________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qrg6_hw_attacks_grok_r3.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qrg6_hw_attacks_grok_r3.py:17: in <module>
    from experiments import qblock_hardware_run as run
E   ModuleNotFoundError: No module named 'experiments'
____________ ERROR collecting tests/test_qrg6_hw_attacks_grok_r4.py ____________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qrg6_hw_attacks_grok_r4.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qrg6_hw_attacks_grok_r4.py:17: in <module>
    from tests import test_qblock_registration6_hw as old
E   ModuleNotFoundError: No module named 'tests'
______________ ERROR collecting tests/test_qrg6_hw_provenance.py _______________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qrg6_hw_provenance.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qrg6_hw_provenance.py:12: in <module>
    from experiments import qblock_hardware_run as run
E   ModuleNotFoundError: No module named 'experiments'
____________ ERROR collecting tests/test_qrg6_hw_resume_missing.py _____________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qrg6_hw_resume_missing.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qrg6_hw_resume_missing.py:10: in <module>
    from experiments import qblock_hardware_run as run
E   ModuleNotFoundError: No module named 'experiments'
____________ ERROR collecting tests/test_qrg6_hw_terminal_error.py _____________
ImportError while importing test module '/home/user/simulation-theory/tests/test_qrg6_hw_terminal_error.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/local/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_qrg6_hw_terminal_error.py:18: in <module>
    from experiments import qblock_hardware_run as run
E   ModuleNotFoundError: No module named 'experiments'
=========================== short test summary info ============================
ERROR tests/test_ibm_readonly.py
ERROR tests/test_qblock_registration6.py
ERROR tests/test_qblock_registration6_hw.py
ERROR tests/test_qblock_registration6_mutants.py
ERROR tests/test_qrg6_hw_attacks_grok.py
ERROR tests/test_qrg6_hw_attacks_grok_r3.py
ERROR tests/test_qrg6_hw_attacks_grok_r4.py
ERROR tests/test_qrg6_hw_provenance.py
ERROR tests/test_qrg6_hw_resume_missing.py
ERROR tests/test_qrg6_hw_terminal_error.py
!!!!!!!!!!!!!!!!!!! Interrupted: 10 errors during collection !!!!!!!!!!!!!!!!!!!
======================== 7 skipped, 10 errors in 3.33s ========================= passes.
5. A04 rest: experiments/walk_momentum_plan.py / quantum/momentum_run.py default outputs must not coincide with
   tracked snapshot files; refuse collisions.

## Format and acceptance
Every changed or new file COMPLETE after a line FILE: path, one fenced block, then its SHA-256 (UTF-8, LF, final
newline). Put all of them in one attachment QA-RA-handoff.txt AND save that file byte-for-byte as plain text to
Google Drive folder 1Asj5WLJhbKTPoz7B-srPEV0zMjjSAln- named RA-handoff_ChatGPT_2026-12-24.txt, then give its
Drive file id. Paste real pytest output for every new test and for tests/test_schwinger_run.py. Each fix needs a
test that fails on the old code (say which). Do not submit any IBM job, do not change any frozen registration
(PREREG, PREREG_V2, PREREG_NOISE, walk or momentum PREREGs) and do not change run records under runs/quantum/.
Then give a fresh WHOLE engineering score for PR 106 plus your fixes, with sub-scores.
