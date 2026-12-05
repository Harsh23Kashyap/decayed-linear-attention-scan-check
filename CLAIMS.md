# Claims

Every sentence and number planned for the site or the email. Evidence paths are relative to the package root.

## C1

With decay at gamma 0.9, the paper's decayed operator scanned with Blelloch disagreed with the paper's decayed serial update by a relative error of 9.6e-2 to 1.95e-1 on 20 of 20 synthetic instances.

- Label: actual local execution
- Evidence: results/extension/summary.json#/by_gamma/0.9/rows, results/extension-validation.json#/recomputed/primary_endpoint
- Display values: 0.9, 9.6e-2, 1.95e-1, 20, 20

## C2

The decayed operator as read from the paper is not associative: its residual on three random segments was 4.7e-2 to 1.8e-1 on 20 of 20 instances.

- Label: actual local execution
- Evidence: results/extension/summary.json#/by_gamma/0.9/rows
- Display values: 4.7e-2, 1.8e-1, 20, 20

## C3

A corrected operator, G = rho_B^2 G_A + G_B + rho_B S_B C_A, matched its own serial form to 1.9e-16 to 4.1e-16 on 20 of 20 instances, against a tolerance of 1e-10.

- Label: actual local execution
- Evidence: results/extension/summary.json#/by_gamma/0.9/rows
- Display values: 2, 1.9e-16, 4.1e-16, 20, 20, 1e-10

## C4

With decay off, Theorem 1 and Theorem 2 reproduce: worst relative error 8.0e-16 over 18 comparisons on 3 instances.

- Label: actual local execution
- Evidence: results/baseline/summary.json, BASELINE_FIDELITY.md
- Display values: 8.0e-16, 18, 3, 1

## C5

The same result held at gamma 0.5 and 0.99, each on 20 of 20 instances.

- Label: actual local execution
- Evidence: results/extension/summary.json#/by_gamma/0.5/verdict, results/extension/summary.json#/by_gamma/0.99/verdict
- Display values: 0.5, 0.99, 20, 20

## C6

Fixing only the single-token step does not repair the scan: that variant folds exactly onto serial but its Blelloch scan still differs by 1.3e-1 to 4.6e-1.

- Label: actual local execution
- Evidence: results/extension/summary.json#/by_gamma/0.9/rows
- Display values: 1.3e-1, 4.6e-1

## C7

An independent validator recomputed 720 of 720 values within tolerance and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json
- Display values: 720, 720, 6, 6

## C8

A clean rerun reproduced 1080 of 1080 values bitwise.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 1080, 1080

## C9

All results are on synthetic inputs at n = 64, d = 16, dv = 8 in float64; no author code exists to compare with, and the dense decayed reference is our own choice.

- Label: actual local execution
- Evidence: PROTOCOL.md
- Display values: 64, 16, 8

