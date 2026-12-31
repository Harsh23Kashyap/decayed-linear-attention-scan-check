# Checking the decayed scan in Higher-order Linear Attention

[Study website](https://harsh23kashyap.github.io/decayed-linear-attention-scan-check/)

This is an independent study of Higher-order Linear Attention (arXiv 2510.27258v3, Zhang, Qin, Wang and Gu). The paper computes second-order attention from fixed-size prefix summaries, as a serial update (Theorem 1) and as a parallel prefix scan over a concatenation operator (Theorem 2). We reimplemented both theorems in NumPy from the written equations.

## Reproduction

With decay off, Theorems 1 and 2 reproduce: worst relative error 8.0e-16 over 18 comparisons on 3 instances, against a dense masked reference (tolerance 1e-10).

## Study question

With exponential decay on, does an exclusive Blelloch scan under the paper's decayed concatenation operator give the same outputs as the paper's decayed serial update, as Theorem 2 states?

## Study finding

At gamma 0.9, on 20 of 20 synthetic instances (seeds 1000 to 1019; n = 64, d = 16, dv = 8, float64), the scan differed from the serial update by a relative error of 9.6e-2 to 1.95e-1, above the sealed 1e-3 floor. The operator as we read it is not associative: its residual on G was 4.7e-2 to 1.8e-1 on 20 of 20. The same verdict held at gamma 0.5 and 0.99, 20 of 20 each.

Controls on the same inputs:

- Decay off: the reproduction above.
- Gamma-squared operator, G = rho_B^2 G_A + G_B + rho_B S_B C_A (a setup choice in our reading of the equations): scan matched its serial form to 1.9e-16 to 4.1e-16 on 20 of 20.

We read this as a setup difference in our reading of the written decayed equations, not as an error in the method. The authors have released no code, so we make no claim about their implementation.

## What was reproduced, extended and applied

- Reproduced: Theorems 1 and 2 with decay off, against a dense masked reference.
- Extended and measured: the decayed operator, a single-token variant (serial_matched) and a gamma-squared variant, at three gammas, under a sealed protocol (PROTOCOL.md, results/freeze.json).
- Application: a static site (website/) with a case inspector over the 60 instances and a case-card export that a checker verifies.

## Install and run

Needs uv 0.11 or later, Python 3, and Node with npm for the site.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Tests: 12 of 12 pass. The sealed run, validator and clean rerun each refuse to overwrite their outputs, so run them in a fresh copy:

```
cd environment
.venv/bin/python ../scripts/run_extension.py
.venv/bin/python ../validate/validate_extension.py
.venv/bin/python ../scripts/rerun_clean.py
```

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels

Primary and control results: actual local execution. Validator: separately implemented local validation (720 of 720 values within tolerance, 6 of 6 planted corruptions rejected). Rerun: clean rerun (1080 of 1080 values bitwise equal). Site: locally QA checked. Hosting: awaiting deployment.

## Limits

- Synthetic random inputs at n = 64, d = 16, dv = 8 in float64 only. No trained model, float32, normalized output, third-order or AHLA variant, or longer sequence.
- The decayed dense reference is our own choice; the paper writes none.
- A reading or transcription error on our side would change the conclusion. The exact formulas are in FINDINGS.md.
- Unrun: a clean rerun of the undecayed baseline, a novelty search for a published correction, and independent recomputation of the chunked and associativity metrics.

## Licenses and credits

Our code is MIT (LICENSE). The paper and its repository are CC BY 4.0. See DATA_AND_LICENSES.md, THIRD_PARTY_NOTICES.md and SOURCES.md.

Built by Harsh Kashyap.

An independent study of Higher-order Linear Attention; not affiliated with or endorsed by its authors.
