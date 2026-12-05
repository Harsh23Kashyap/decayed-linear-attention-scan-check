# tests

test_hla.py: 12 unit tests (some parametrized) for src/hla.py and the runners. They cover Theorem 1 without decay, the dense reference at gamma 1, agreement of all variants without decay, the corrected serial form against the dense reference with decay, single-token fold equivalences, the scan's power-of-two check, the verdict rules, disjoint development and evaluation seeds, and the runners' refusal to start without a valid seal or to overwrite output. Run with `environment/.venv/bin/python -m pytest -q tests`.
