"""Clean rerun of the sealed extension into results/rerun-1/, using the sealed instance() and classify() unchanged."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as ext  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun-1")


def main():
    problems = ext.integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    os.makedirs(OUT)
    started = time.time()
    by_gamma = {}
    for gamma in (ext.PRIMARY_GAMMA,) + ext.SECONDARY_GAMMAS:
        rows = []
        for seed in ext.EVAL_SEEDS:
            row = ext.instance(seed, gamma)
            rows.append(row)
            ext.integrity.append_progress(os.path.join(OUT, "progress.jsonl"), row)
        by_gamma[str(gamma)] = {"rows": rows, "verdict": ext.classify(rows)}
    summary = {"primary_verdict": by_gamma[str(ext.PRIMARY_GAMMA)]["verdict"], "by_gamma": by_gamma,
               "seconds": round(time.time() - started, 2), "bytecode_off": sys.dont_write_bytecode}
    with ext.integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({"primary_verdict": summary["primary_verdict"], "seconds": summary["seconds"]}))


if __name__ == "__main__":
    main()
