# Data and licenses

| Item | Source | License | How it is used |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this study | MIT (LICENSE) | all runs and the site |
| Higher-order Linear Attention, arXiv 2510.27258v3 | https://arxiv.org/abs/2510.27258 | CC BY 4.0 (copy in https://github.com/yifanzhang-pro/HLA, commit f871e74) | equations reimplemented; no text or figures copied into the site beyond short cited formulas |
| Input data | generated: numpy default_rng with seeds 0 to 2 (development) and 1000 to 1019 (evaluation) | MIT, as our code | synthetic q, k, v; no external dataset |
| Results (results/) | produced here | MIT, as our code | evidence for claims.json |

No third-party code is copied into this package. The paper PDF and source stay in the shared cache outside the package.
