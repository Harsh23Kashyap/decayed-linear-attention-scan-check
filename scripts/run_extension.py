"""Sealed extension: decayed Theorem 2 on the evaluation cohort. Checks the seal; refuses to overwrite results/extension/."""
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

EVAL_SEEDS = tuple(range(1000, 1020))
N, D, DV = 64, 16, 8
PRIMARY_GAMMA = 0.9
SECONDARY_GAMMAS = (0.5, 0.99)
H1_PAPER_FLOOR = 1e-3
EXACT_TOL = 1e-10


def instance(seed, gamma):
    q, k, v = hla.make_inputs(seed, N, D, DV)
    ref = hla.dense_decayed_reference(q, k, v, gamma)
    row = {"seed": seed, "gamma": gamma}
    for var in hla.VARIANTS:
        ser = hla.serial(q, k, v, gamma, var)
        ble = hla.blelloch(q, k, v, gamma, var)
        row[var] = {
            "blelloch_vs_serial": hla.rel_err(ble, ser),
            "left_fold_vs_serial": hla.rel_err(hla.left_fold(q, k, v, gamma, var), ser),
            "chunked_w8_vs_blelloch": hla.rel_err(hla.chunked(q, k, v, gamma, var, 8), ble),
            "serial_vs_dense_ref": hla.rel_err(ser, ref),
            "blelloch_vs_dense_ref": hla.rel_err(ble, ref),
            "assoc_residual": hla.associativity_residual(seed, D, DV, gamma, var),
        }
    return row


def classify(rows):
    paper = [r["paper"]["blelloch_vs_serial"] for r in rows]
    corr = [r["corrected"]["blelloch_vs_serial"] for r in rows]
    if all(p > H1_PAPER_FLOOR for p in paper) and all(c <= EXACT_TOL for c in corr):
        return "H1"
    if all(p <= EXACT_TOL for p in paper):
        return "H0"
    if all(c > EXACT_TOL for c in corr):
        return "H2"
    return "inconclusive"


def main():
    if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
        sys.exit("no seal at results/freeze.json")
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    out_dir = os.path.join(PKG, "results", "extension")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    started = time.time()
    by_gamma = {}
    for gamma in (PRIMARY_GAMMA,) + SECONDARY_GAMMAS:
        rows = []
        for seed in EVAL_SEEDS:
            row = instance(seed, gamma)
            rows.append(row)
            integrity.append_progress(progress, row)
        by_gamma[str(gamma)] = {"rows": rows, "verdict": classify(rows)}
    summary = {
        "cohort": "evaluation", "seeds": list(EVAL_SEEDS), "n": N, "d": D, "dv": DV,
        "primary_gamma": PRIMARY_GAMMA, "primary_verdict": by_gamma[str(PRIMARY_GAMMA)]["verdict"],
        "by_gamma": by_gamma, "numpy": np.__version__, "python": platform.python_version(),
        "seconds": round(time.time() - started, 2), "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({"primary_verdict": summary["primary_verdict"],
                      "secondary": {g: by_gamma[g]["verdict"] for g in by_gamma}}))


if __name__ == "__main__":
    main()
