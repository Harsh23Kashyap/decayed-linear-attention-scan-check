# FEASIBILITY

Checked 2026-12-01 on an Apple M4 Pro laptop, macOS (Darwin 25.6.0), 25 GiB free disk.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv.
- numpy 2.3.5, pytest 8.4.2, pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 e65e833d5fe55836321d021ecd05b860065e70109150abd335419aea58c33503).

## Install commands actually used

```
cd environment
uv lock
uv sync
.venv/bin/python -c "import numpy, pytest, sys; print(sys.version.split()[0], numpy.__version__, pytest.__version__)"
```

Printed: 3.13.14 2.3.5 8.4.2.

## Pinned inputs

- Paper PDF, arXiv 2510.27258v3: sha256 81887193a9aca5fa2c296516c11959fb08e99be28de875dede6b6253fbd9f14d.
- Paper LaTeX source main.tex, arXiv e-print v3: sha256 7b41af479fd9aa95744b8fe8d24a29c66e324c2cc53b46722de77ebdfd97c993.
- No code, data or weights are downloaded. Inputs are synthetic, drawn with numpy.random.default_rng(seed).

## Preflight

- Unit tests: 12 of 12 passed in 0.41 s (tests/test_hla.py).
- Baseline (decay off, 3 development instances): 3.4 s wall time, worst relative error 8.0e-16.
- Expected extension cost: 20 instances x 3 gamma values x 3 operator variants, each a Blelloch scan, a serial pass, a left fold, a chunked pass and an O(n^3) dense reference at n = 64. Estimate under 2 minutes on CPU; not yet measured on the evaluation cohort.
- Disk use: under 50 MB including the virtual environment.
