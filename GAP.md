# GAP

## Demonstrated

Higher-order Linear Attention (arXiv 2510.27258v3) shows, by algebra only, that second-order attention (Q K^T)(Q K^T)^T V can be computed causally from constant-size prefix summaries S, C, m plus two correction terms G and h (Theorem 1, Section 3.1), and that a Blelloch scan under a semidirect-product operator gives the same per-token outputs as the serial recurrence (Theorem 2, Section 4.2). Section 4.3 extends both to exponential decay gamma in (0, 1) with a decayed concatenation operator and a decayed serial update, and Theorem 2 is stated to hold "either (no decay) or (with decay)". The paper reports no experiments: 0 tables, 0 measured numbers. Assumptions: zero-initialized state, exact arithmetic, no ridge term.

## Reproducible here

All of it at small scale on CPU. The claims are identities, so random synthetic Q, K, V at n = 64, d = 16, dv = 8 test the same statement as any larger size. The baseline (BASELINE_FIDELITY.md) reproduces Theorem 1 and Theorem 2 with decay off on 3 development instances, worst relative error 8.0e-16.

## Weakness

The decayed case is written down twice and the two versions disagree. The serial update (Section 4.3, Algorithm 1 line 961 of the source) is G_t = gamma G_{t-1} + k_t k_t^T C_{t-1}. The decayed concatenation (Section 4.3) is G = rho_B G_A + G_B + S_B (rho_B C_A), whose single-token case is G_t = gamma G_{t-1} + gamma k_t k_t^T C_{t-1}. The proof of Theorem 2 says the serial map "coincides with" the operator on single-token segments, which is false for gamma < 1 by that factor of gamma. Expanding the operator on three segments by hand also gives (A then B) then C with the cross-term S_B C_A scaled by rho_B rho_C and A then (B then C) with it scaled by rho_B rho_C^2, so the stated operator is not associative for gamma < 1, which Theorem 2's proof relies on. A third point: with S and C each decayed by gamma per step, the product S_t C_t decays by gamma^2 per step, so a G that subtracts its future-pair terms exactly has to decay by gamma^2 too. This is our derivation, not a statement in the paper, and it is what the protocol tests.

## Prior work

Not searched (quick depth). The closest work met in the reading is the paper's own related-work section (Section 8, skimmed), which places HLA beside linear attention and state-space models; none of those was read here, so whether a decayed semidirect product of this form has been corrected elsewhere is unknown.

## Outcomes

- Useful: on the sealed evaluation cohort the paper's decayed scan and the paper's decayed serial update disagree well above roundoff, the stated operator fails associativity, and a gamma-squared operator restores scan-equals-serial and associativity at roundoff. That would mean Theorem 2 with decay needs a corrected operator, and gives one.
- Tie or null: the paper's decayed scan and serial agree at roundoff. Theorem 2 with decay then holds as written and our hand algebra was wrong.
- Failure of our fix: the gamma-squared operator also misses roundoff. The paper's decayed case would still be inconsistent, but we would have no working correction.
