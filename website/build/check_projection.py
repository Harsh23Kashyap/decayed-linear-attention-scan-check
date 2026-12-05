"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    for k in ("n", "d", "dv", "seeds", "primary_gamma", "primary_verdict"):
        if data["setup"].get(k) != summary[k]:
            problems.append(f"setup.{k} differs from results/extension/summary.json")
    if set(data["gammas"]) != set(summary["by_gamma"]):
        problems.append("gamma set differs")
    for g, v in summary["by_gamma"].items():
        got = data["gammas"].get(g, {})
        if got.get("verdict") != v["verdict"] or got.get("rows") != v["rows"]:
            problems.append(f"gamma {g} rows or verdict differ from results/extension/summary.json")
    base = json.load(open(os.path.join(PKG, "results", "baseline", "summary.json")))
    for k in ("seeds", "tolerance", "worst_rel_err", "within_tolerance", "rows"):
        if data.get("baseline", {}).get(k) != base[k]:
            problems.append(f"baseline.{k} differs from results/baseline/summary.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
