"""Discriminating-power check on the development slice (seeds 0 to 2), decay on. Refuses to overwrite."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import hla  # noqa: E402
from prt import integrity  # noqa: E402

DEV_SEEDS = (0, 1, 2)
N, D, DV, GAMMA = 64, 16, 8, 0.9


def main():
    out = os.path.join(PKG, "results", "dev-power", "summary.json")
    rows = []
    for seed in DEV_SEEDS:
        q, k, v = hla.make_inputs(seed, N, D, DV)
        row = {"seed": seed}
        for var in hla.VARIANTS:
            ser = hla.serial(q, k, v, GAMMA, var)
            row[var] = {
                "blelloch_vs_serial": hla.rel_err(hla.blelloch(q, k, v, GAMMA, var), ser),
                "assoc_residual": hla.associativity_residual(seed, D, DV, GAMMA, var),
            }
        rows.append(row)
    with integrity.open_new(out) as f:
        json.dump({"slice": "development", "gamma": GAMMA, "n": N, "d": D, "dv": DV, "rows": rows}, f, indent=1)
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
