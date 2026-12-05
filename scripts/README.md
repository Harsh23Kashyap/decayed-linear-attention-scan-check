# scripts

- run_baseline.py: decay off, development seeds 0 to 2; writes results/baseline/.
- dev_power_check.py: decay on, development seeds 0 to 2; writes results/dev-power/.
- run_extension.py: sealed; checks results/freeze.json, then runs evaluation seeds 1000 to 1019 at three gammas into results/extension/.
- rerun_clean.py: not sealed; calls run_extension.instance() and classify() unchanged and writes results/rerun-1/ and results/rerun.json.

Every runner refuses to overwrite its output directory. Run them with environment/.venv/bin/python.
