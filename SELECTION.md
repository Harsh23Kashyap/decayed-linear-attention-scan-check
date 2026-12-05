# SELECTION


## Candidate 1: Higher-order Linear Attention (HLA)

- Venue and year: arXiv preprint 2510.27258, v1 2025-10-31, v3 2026-05-14 (read v3).
- Authors: Yifan Zhang (Princeton University), Zhen Qin (no affiliation printed), Mengdi Wang (Princeton University), Quanquan Gu (University of California, Los Angeles). Gu is last author. Affiliations from the title block of the v3 LaTeX source.
- Open access: https://arxiv.org/abs/2510.27258v3
- Code: https://github.com/yifanzhang-pro/HLA (commit f871e74907c1180ec0104b503e21e4cb64740438). The repo holds the paper PDF, a project page and two images. It contains no runnable code. LICENSE file: Creative Commons Attribution 4.0 International.
- Data: none. The paper is algorithmic and reports no experiments; every claim is an algebraic identity or a complexity statement.
- Feasibility gate:
  - authorship: pass (Gu is an author, UCLA affiliation printed)
  - access: pass (arXiv PDF and LaTeX source)
  - artifact: pass with a caveat. No released code, so the reproduction is a fresh NumPy implementation from the paper's equations, Algorithm 1 and the scan operators. NumPy installs with pip.
  - data: pass (synthetic random Q, K, V)
  - compute fit: pass. The checks are dense matrix products at n up to a few thousand and d up to 64; estimated seconds to a few minutes per run on CPU, well under 15 minutes each with the clean rerun.
  - scale: pass. Exactness identities hold at any n and d, so a small scale tests the same claim.
- Substance scores: scientific value 18/30 (exact masked streaming and scan equivalence are the paper's main contributions; no learned-model evidence exists to check), centrality 22/25 (Theorems 1 and 2 are the paper's core), headroom 14/20 (the decayed masked operator is stated but its exact target is not written down; the decayed semidirect product and the decayed serial update in Section 4.3 differ in where the factor gamma enters the cross-term, which a run can test), scale invariance 14/15, application and fit 7/10 (efficient attention is on his homepage research list). Total 75/100.

## Candidate 2: Tensor Product Attention Is All You Need (TPA, T6)

- Venue and year: NeurIPS 2025 (Spotlight); arXiv 2501.06425 v7.
- Authors: Yifan Zhang, Yifeng Liu, Huizhuo Yuan, Zhen Qin, Yang Yuan, Quanquan Gu, Andrew Chi-Chih Yao (from arXiv metadata). Affiliations not checked because the paper failed the compute gate first.
- Open access: https://arxiv.org/abs/2501.06425
- Code: https://github.com/tensorgi/TPA, LICENSE file: MIT License, "Copyright (c) 2025 tensorgi".
- Data: FineWeb-Edu-100B and OpenWebText (named in the README).
- Feasibility gate: fail on compute fit. The README states "A100 and H100 are recommended. At least 8*80G VRAM is needed." The headline claim is language-model pretraining quality against MHA, MQA, GQA and MLA; a CPU-sized model would not show that comparison.
- Substance scores: not scored, gate failed.

## Chosen paper

Chosen paper: Higher-order Linear Attention (arXiv 2510.27258v3). It is the first candidate and passed every gate item, with the caveat that no code was released, so the experiment reimplements the published identities in NumPy and checks them against the dense masked definition on synthetic data. Candidate 2 failed the compute gate.
