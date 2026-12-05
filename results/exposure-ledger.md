# Exposure ledger

Every look at data before the seal, newest last.

| Date | What was run | Seeds | Gamma | What was seen |
|---|---|---|---|---|
| 2026-12-01 | tests/test_hla.py | 7 (test only) | 1.0, 0.8 | pass or fail of 12 unit tests |
| 2026-12-01 | scripts/run_baseline.py | 0, 1, 2 (development) | 1.0 | all 18 relative errors, worst 8.0e-16 |
| 2026-12-01 | scripts/dev_power_check.py | 0, 1, 2 (development) | 0.9 | paper scan vs serial 0.111 to 0.116; serial_matched 0.271 to 0.462; corrected 2.3e-16 to 3.4e-16; associativity residuals in results/dev-power/summary.json |

Evaluation seeds 1000 to 1019: not touched before the seal.

After the seal:

| Date | What was run | Seeds | Gamma | What was seen |
|---|---|---|---|---|
| 2026-12-01 | scripts/run_extension.py (sealed, one run) | 1000 to 1019 (evaluation) | 0.9, 0.5, 0.99 | all values in results/extension/summary.json |

