# PROTOCOL

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 at quick depth. Sealed with prt seal; the hashes are in results/freeze.json. Before the seal, only the development seeds 0, 1 and 2 and test seed 7 were run (results/exposure-ledger.md).

## Question

Does Theorem 2 of Higher-order Linear Attention (arXiv 2510.27258v3) hold with exponential decay as written, that is, does an exclusive Blelloch scan under the stated decayed concatenation operator reproduce the stated decayed serial recurrence for second-order masked HLA?

## Hypothesis

H1: for gamma = 0.9 the paper's decayed operator (G = rho_B G_A + G_B + S_B (rho_B C_A), same rule for h) gives Blelloch outputs that differ from the paper's decayed serial outputs (G_t = gamma G_{t-1} + k_t k_t^T C_{t-1}) by more than 1e-3 relative error, because the operator is not associative and its single-token case carries an extra factor gamma on the cross-term. A corrected operator G = rho_B^2 G_A + G_B + rho_B S_B C_A (serial form G_t = gamma^2 G_{t-1} + gamma k_t k_t^T C_{t-1}) gives Blelloch outputs equal to its own serial outputs within 1e-10. Mechanism: S and C each decay by gamma, so S_t C_t and the correction G_t that cancels its future pairs decay by gamma^2. H0 and H2 are defined under Analysis plan.

## Data

Synthetic. For each seed, numpy.random.default_rng(seed) draws q and k of shape (64, 16) from a standard normal divided by 4 (sqrt(16)), then v of shape (64, 8) from a standard normal, in that order (src/hla.py make_inputs). float64. No external data.

## Evaluation cohort

Seeds 1000 to 1019 (20 instances), fixed now. Development seeds 0, 1, 2 were used before the seal and are excluded. Why 20: the outcome per instance is binary (on the predicted side of the threshold or not); with 20 of 20 on the predicted side, the one-sided 95% Clopper-Pearson lower bound on the per-instance rate is 0.861, which clears a precision floor of 0.85. 19 of 19 gives 0.854 and 18 of 18 gives 0.847, so 19 is the smallest size that clears the floor; 20 is used for a round count with one instance of margin.

## Methods

For each instance and each gamma in {0.9 (primary), 0.5, 0.99 (secondary)}, and each operator variant in {paper, serial_matched, corrected}, scripts/run_extension.py computes: the serial recurrence; the exclusive Blelloch scan over 64 single-token segments followed by the local inclusive step; a left-to-right fold of single-token segments; a two-level chunked scheme at width 8; the dense decayed reference; and an associativity residual on three random segments of lengths 3, 5 and 4 drawn from the same seed. serial_matched is the operator whose single-token case equals the paper's serial update (cross-term S_B C_A with no rho_B); it tests whether the paper's serial form can be made consistent by fixing the operator alone.

Mechanism check: the associativity residual ||(A then B) then C minus A then (B then C)|| / ||(A then B) then C|| on the G component. If H1's mechanism is right, the paper and serial_matched residuals are far above roundoff and the corrected residual is at roundoff (below 1e-12), on every instance.

## Control

The undecayed case (gamma = 1), where all three variants coincide and the paper's Theorem 2 is reproduced (BASELINE_FIDELITY.md, worst error 8.0e-16 on the development slice). Within the decayed run, the corrected variant is the equally informed control: same inputs, same scan code, only the decay exponent on G and h and the placement of rho_B differ.

## Primary endpoint

Per instance at gamma = 0.9: paper_err = rel_err(Blelloch paper, serial paper) and corr_err = rel_err(Blelloch corrected, serial corrected), with rel_err(x, ref) = max_t ||x_t - ref_t|| / max_t ||ref_t||. Numerical target for H1: paper_err > 1e-3 and corr_err <= 1e-10 on all 20 instances.

## Analysis plan

- Independent unit: one seed (one random Q, K, V instance). No clustering: instances share no data.
- Classification over the 20 primary instances (scripts/run_extension.py classify): H1 if every paper_err > 1e-3 and every corr_err <= 1e-10; H0 if every paper_err <= 1e-10; H2 if every corr_err > 1e-10; otherwise inconclusive.
- Minimum detectable effect: the outcome is a separation of scales, not a mean difference. On the development slice paper_err was 0.111 to 0.116 and corr_err 2.3e-16 to 3.4e-16, so the gap between the two thresholds (1e-3 and 1e-10) is crossed by about 2 orders of magnitude on each side. With 3 development instances showing that, a 20-instance cohort cannot fail to resolve the endpoint unless the effect changes sign across seeds.
- Discordant-pair floor and equivalence margin: no paired comparison of means is made, so there is no discordant-pair test. A tie (H0) is the equivalence outcome, with margin 1e-10.
- Seeds: 1000 to 1019 for data; the computation has no other randomness.
- Inconclusive: any mix of instances on both sides of a threshold is reported as inconclusive with every per-instance value.

## Secondary measures

- The same classification at gamma = 0.5 and gamma = 0.99.
- serial_matched: Blelloch vs serial, and associativity residual.
- Left fold vs serial for each variant (single-token consistency, separate from associativity).
- Chunked width 8 vs Blelloch for each variant (tree-shape dependence).
- Serial and Blelloch outputs vs the dense decayed reference o_t = q_t^T sum_{i<=j<=t} gamma^(2t-i-j) k_i k_i^T q_j v_j^T. This reference is our choice; the paper does not write a decayed dense target. It is reported, not used for the primary endpoint.

## Costs

CPU only. Estimate under 2 minutes wall time for 20 seeds x 3 gammas (development check of 3 seeds at one gamma took 0.3 s, with a Blelloch scan, a serial pass and an associativity check per variant; the dense reference and the extra passes add work). Run through prt heavy.

## Rerun tolerance

A clean rerun in a fresh output directory must reproduce the primary verdict and every per-instance value to within 1e-12 absolute difference for quantities at roundoff, and 1e-9 relative difference for quantities above 1e-6. NumPy matrix products can change summation order across BLAS builds, so bitwise equality is not required.

## Failure handling

A crash or a seal mismatch is kept with its log and receipt; nothing is overwritten. A fix to code goes in AMENDMENT-1.md with the reason, a new seal is not made over the old one, and the rerun writes a new run directory. If the primary verdict is H0 or H2 or inconclusive, it is reported as such with every value; the hypothesis is not revised after seeing the evaluation cohort.

## Validation scope

What this can show: whether the paper's written decayed operator and written decayed serial update agree, and whether one specific correction makes them agree, for second-order masked HLA at n = 64, d = 16, dv = 8 in float64. What it cannot show: anything about trained models, the normalized output's numerical behaviour, float32, the third-order or AHLA extensions, larger n, or which decayed dense target the authors intended.

## Unrun

- The extension itself: cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py
- Clean rerun of the extension: run_extension.py writes only results/extension/, so a rerun needs an output-directory argument added through AMENDMENT-1.md before it can run.
- Novelty search for prior corrections of the decayed operator: not searched (quick depth).
