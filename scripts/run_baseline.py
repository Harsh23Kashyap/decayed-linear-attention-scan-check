"""Baseline: Theorems 1 and 2 with decay off, development slice only. Refuses to overwrite results/baseline/."""
import json
import os
import platform
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import hla  # noqa: E402
from prt import integrity  # noqa: E402

DEV_SEEDS = (0, 1, 2)
N, D, DV = 64, 16, 8
TOL = 1e-10


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    rows = []
    for seed in DEV_SEEDS:
        q, k, v = hla.make_inputs(seed, N, D, DV)
        ref = hla.serial(q, k, v, 1.0, "paper")
        checks = {
            "serial_vs_dense_theorem1": hla.rel_err(ref, hla.dense_masked_theorem1(q, k, v)),
            "blelloch_vs_serial": hla.rel_err(hla.blelloch(q, k, v, 1.0, "paper"), ref),
            "left_fold_vs_serial": hla.rel_err(hla.left_fold(q, k, v, 1.0, "paper"), ref),
        }
        for w in (4, 8, 16):
            checks[f"chunked_w{w}_vs_serial"] = hla.rel_err(hla.chunked(q, k, v, 1.0, "paper", w), ref)
        row = {"seed": seed, "n": N, "d": D, "dv": DV, "gamma": 1.0, "rel_err": checks}
        rows.append(row)
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), row)
    worst = max(e for r in rows for e in r["rel_err"].values())
    summary = {
        "slice": "development", "seeds": list(DEV_SEEDS), "tolerance": TOL, "worst_rel_err": worst,
        "within_tolerance": worst <= TOL, "numpy": np.__version__, "python": platform.python_version(),
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "rows": rows,
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({"worst_rel_err": worst, "within_tolerance": worst <= TOL}))


if __name__ == "__main__":
    main()
