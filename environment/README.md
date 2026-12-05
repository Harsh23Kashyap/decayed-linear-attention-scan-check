# Environment

Needs uv (0.11 or later) and nothing else; uv fetches CPython 3.13 if it is missing.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Runners take no arguments and are run with the same interpreter:

```
.venv/bin/python ../scripts/run_baseline.py       # decay off, development seeds 0 to 2
.venv/bin/python ../scripts/dev_power_check.py    # decay on, development seeds 0 to 2
.venv/bin/python ../scripts/run_extension.py      # sealed, evaluation seeds 1000 to 1019
```

Each runner refuses to start if its output directory already exists. run_extension.py also refuses unless results/freeze.json exists and every sealed file still matches its hash. No network access and no credentials are needed.
