# IDEAS

## Candidates

1. Decayed Theorem 2 check. Test whether the paper's decayed concatenation operator is associative and whether its Blelloch scan matches the paper's decayed serial update; propose and test a gamma-squared correction on G and h. Mechanism: S and C each decay by gamma, so their product, and the correction G that cancels part of it, decays by gamma^2.
2. Float32 cancellation. The output subtracts two growing terms, S_t C_t and G_t. Measure how the float32 error against a float64 reference grows with n, compared with first-order linear attention at the same n. Mechanism: catastrophic cancellation when S_t C_t and G_t are close in norm.
3. Ridge bias. Algorithm 1 allows S + lambda I; Section 5.1 says this breaks exactness. Measure the output deviation as a function of lambda and n. Lower priority: the paper already states the effect qualitatively.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, Higher-order Linear Attention (arXiv 2510.27258v3), Sections 4.2 and 4.3, which state the decayed operator and the decayed serial update that candidate 1 tests. No later work was read.

## Chosen hypothesis

Candidate 1. Hypothesis: for gamma in (0, 1), the paper's decayed concatenation operator is not associative, and its exclusive Blelloch scan does not reproduce the paper's decayed serial outputs; a corrected operator G = rho_B^2 G_A + G_B + rho_B S_B C_A (and the same rule for h), whose single-token case is G_t = gamma^2 G_{t-1} + gamma k_t k_t^T C_{t-1}, is associative and its scan equals its serial recurrence. The outcomes that can be told apart:

- H1 (operator wrong, fix works): paper scan-vs-serial relative error above 1e-3 and corrected below 1e-10 on every evaluation instance.
- H0 (paper right): paper scan-vs-serial at or below 1e-10.
- H2 (both wrong): corrected scan-vs-serial above 1e-10.

Anything else (mixed results across instances) is inconclusive and reported as such.
