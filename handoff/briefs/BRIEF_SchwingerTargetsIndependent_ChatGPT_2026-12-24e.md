# Brief QE (ChatGPT): independent exact targets for the four-site Schwinger test

Repo ChapmIndustries/simulation-theory, commit f221cbd08d9798f2c1fd9878b70e033baf2dc8af. Goal: a second, independent computation of the exact numbers our hardware and noise runs are judged against, so a bug in our target code cannot hide.

Read ONLY docs/contracts/CONTRACT_Schwinger_v0.2.md and the registration dictionary PREREG in src/simtheory/quantum/schwinger_v1.py (the parameters: sites, triple, hop, mass, field, ticks, field_ticks). Do NOT read the implementation (schwinger_v1.py functions, schwinger_world.py, schwinger_circuit.py) until step 3.
1. Write tools/schwinger_targets_independent.py: pure Python, fractions only (no floats, no numpy), from the contract's definitions. For each registered tick 2..7 output: the exact model distribution over the 4-qubit outcomes with the final diagonal dropped (as the contract defines), the field-free distribution, and the exact particle density, all as reduced fractions. Print a canonical JSON and its BLAKE2b-256.
2. tests/test_schwinger_targets_independent.py: unit tests for your building blocks (charge conservation, unitarity of each rational step on random basis states, tick 0 matches the initial state).
3. Only now compare against simtheory.quantum.schwinger_v1.targets(tick, PREREG) for every tick: equal or not, and if not, the first differing outcome and which of you matches the contract text (quote it).
Deliver every file COMPLETE after a line FILE: path, one fenced block, then its SHA-256; real output from your Python tool. If the contract is ambiguous anywhere, list each ambiguity with the reading you chose. Deny any Google Drive write prompt. Relayed by Claude for Chris.
