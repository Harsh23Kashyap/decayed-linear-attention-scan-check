# Substance

## What an expert learns

As written, the decayed concatenation operator in Theorem 2 of arXiv 2510.27258v3 is not associative, so a Blelloch scan under it misses the decayed serial update by 9.6e-2 to 1.95e-1 at gamma 0.9 (20 of 20 instances), while decaying G and h by gamma squared with the cross-term rho_B S_B C_A makes scan and serial agree to 4.1e-16 or better.

## Strongest objection

The mismatch could come from our reading of the paper's notation, since no author code exists to check against and we chose the decayed dense target ourselves. A kernel that already applies gamma squared to G in practice would never hit this. The finding concerns the written equations at n = 64 in float64, not any trained model.

## Auditor verdict

Accept. 9 of 9 claims match their evidence files and appear verbatim on the site; the control holds (decay off reproduces at 8.0e-16, the corrected operator agrees to 4.1e-16 or better on 20 of 20); the run was sealed, independently validated and rerun bitwise. The finding is narrow (one size, float64, synthetic inputs, a reference we chose) and says so. Details in AUDIT.md.
