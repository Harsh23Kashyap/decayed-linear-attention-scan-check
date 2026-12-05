# Findings

Paper: Higher-order Linear Attention, arXiv 2510.27258v3 (Zhang, Qin, Wang, Gu). Question: with exponential decay switched on, does the exclusive Blelloch scan under the paper's decayed concatenation operator give the same outputs as the paper's decayed serial update, as Theorem 2 states? Evidence label for the primary result: actual local execution, with a separately implemented local validation and a clean rerun.

## Primary result

At gamma = 0.9 on 20 of 20 evaluation instances (seeds 1000 to 1019; n = 64, d = 16, dv = 8, float64), the paper's operator, scanned, disagreed with the paper's serial update by a relative error of 9.6e-2 to 1.95e-1. The protocol's floor for a real mismatch was 1e-3. The verdict, fixed before the run, is H1.

The cause is algebraic. The decayed operator as we read it from the paper is not associative: on three random segments its residual on the G component was 4.7e-2 to 1.8e-1 on 20 of 20 instances. Its single-token case also carries one extra factor of gamma on the cross-term compared with the serial update. This is a difference between two written equations in our setup. The authors have not released code, so we make no claim about their implementation.

## Control

Two controls, both run on the same inputs.

- Decay off (gamma = 1): all three operator variants coincide, and Theorem 1 and Theorem 2 reproduce. The worst relative error was 8.0e-16 over 18 comparisons on the 3 development instances, against a tolerance of 1e-10.
- Corrected operator at gamma = 0.9: G = rho_B^2 G_A + G_B + rho_B S_B C_A, with the matching serial form G_t = gamma^2 G_{t-1} + gamma k_t k_t^T C_{t-1}. Blelloch matched serial to 1.9e-16 to 4.1e-16 on 20 of 20 instances (tolerance 1e-10). Its associativity residual was 1.2e-16 to 2.1e-16. Its serial output matched our dense decayed reference to 1.6e-16 to 3.5e-16. The reasoning: S and C each decay by gamma, so their product, and the G term that cancels its future pairs, decays by gamma^2.

## Secondary results

- The same H1 verdict held at gamma = 0.5 and at gamma = 0.99, each on 20 of 20 instances. The paper scan's error against serial was 9.7e-2 to 3.6e-1 at gamma = 0.5 and 2.5e-2 to 8.7e-2 at gamma = 0.99. The corrected variant stayed at or below 1.1e-15 at both.
- Fixing only the single-token case does not repair the scan. A variant whose single-token step equals the paper's serial update (serial_matched) folds left to right exactly onto serial (difference 0 on 20 of 20). Its Blelloch scan still differs from serial by 1.3e-1 to 4.6e-1 at gamma = 0.9, and its associativity residual is 1.6e-1 to 3.7e-1.

## Checks on the result

- Independent validator (validate/validate_extension.py, imports nothing from src/ or scripts/): recomputed 4 of 6 metrics for 60 rows x 3 variants; 720 of 720 values within tolerance; same H1 verdict. It rejected 6 of 6 planted corruptions.
- Clean rerun in a new output directory, same locked environment: 1080 of 1080 values bitwise equal, all verdicts equal.
- Unit tests: 12 of 12 pass.

## What failed

Nothing crashed. The paper's decayed operator failed the protocol's agreement test on 60 of 60 instances across the three gammas. The validator did not recompute two metrics (chunked width 8 vs Blelloch, and the associativity residual), because the protocol does not specify the random segment draws; for those, the stored values were checked against thresholds only.

## Limits

- Synthetic random inputs only, at n = 64, d = 16, dv = 8, in float64. Nothing here covers trained models, float32, the normalized output, the third-order or AHLA extensions, or longer sequences.
- The paper writes no decayed dense target. The dense reference used here is our own choice, so agreement with it does not say what the authors intended.
- Our implementation comes from the paper's equations; no author code exists to compare with. A reading or transcription error on our side would change the conclusion, which is why the exact formulas are given above.
- The precision floor was 0.85: 20 of 20 gives a one-sided 95% lower bound of 0.861 on the per-instance rate.

## Unrun

- Rerun of the undecayed baseline control: run_baseline.py writes to a fixed directory, so it needs a wrapper or an amendment first.
- Novelty search for an existing published correction of the decayed operator: not done at quick depth.
- Recomputing the chunked and associativity metrics independently: needs the segment draws written into the protocol.
