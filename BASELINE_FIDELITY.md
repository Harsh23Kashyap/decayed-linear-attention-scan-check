# BASELINE_FIDELITY

Written 2026-12-01 before the baseline ran. The authors release no code, outputs, logs or checkpoints (the repository at commit f871e74 holds the PDF, a project page and two images), so there is nothing to replay. The baseline is the smallest run that checks the paper's two exactness claims with decay off, on the development slice only.

## Reported

- Theorem 1 (Section 3.1, page 5): the streaming output o_t = q_t^T (S_t C_t - G_t) equals row t of ((W W^T) Hadamard L) V with W = L Hadamard (Q K^T). Stated as an exact identity.
- Theorem 2 (Section 4.2, page 7): an exclusive Blelloch scan under the masked semidirect product, followed by the local inclusive step, gives the same per-token outputs as the serial recurrence. Stated as exact, with or without decay.
- Figure 1 (page 4): recurrent, parallel and chunk-wise forms are equal for zero-initialized state.
- The paper reports 0 numerical results and 0 tables, so the reported "figure" is exact equality.

## Ours

- NumPy 2.3.5, float64, CPU. Fresh implementation in src/hla.py from the paper's equations; no author code exists.
- Synthetic inputs: q and k standard normal divided by sqrt(d), v standard normal; n = 64 tokens, d = 16, dv = 8.
- Development slice: seeds 0, 1, 2 (3 instances). Evaluation seeds are not touched here.
- Decay off (gamma = 1). Unnormalized output (the normalized form divides by a scalar built from the same states, so it adds no new identity).
- Comparisons per instance: serial vs dense Theorem 1 form; Blelloch scan vs serial; left fold vs serial; chunked scheme at widths 4, 8 and 16 vs serial.

## Tolerance

- Pass if every comparison on every development instance has relative error max_t ||x_t - ref_t|| / max_t ||ref_t|| at or below 1e-10 in float64. Float64 roundoff for these sizes is about 1e-15 to 1e-13, so 1e-10 leaves three orders of headroom while still failing any algebraic mismatch, which would show up near 1e-2 or larger.

## Verdict

Filled 2026-12-01 after the run (actual local execution; results/baseline/summary.json, receipt results/baseline-receipt.json.gz, 3.4 s).

Within tolerance. Worst relative error over 3 development instances x 6 comparisons (18 values) was 8.0e-16, against a tolerance of 1e-10. Theorem 1 and Theorem 2 with decay off reproduce in float64 with this implementation. This says nothing about the decayed case, which the protocol tests.
