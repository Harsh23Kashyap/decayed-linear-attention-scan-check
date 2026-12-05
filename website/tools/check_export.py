"""Check a case card exported by the site against website/public/data.json and claims.json. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def main(path):
    card = json.load(open(path))
    data = json.load(open(os.path.join(HERE, "..", "public", "data.json")))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("card data_sha256 differs from data.json")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= claims:
        problems.append("claim_ids missing or not in claims.json")
    if card.get("setting") == "decay off":
        base = data.get("baseline", {})
        row = next((r for r in base.get("rows", []) if r["seed"] == card.get("seed") and r["gamma"] == card.get("gamma")), None)
        if row is None:
            problems.append("decay-off seed not in data.json baseline")
        else:
            if row["rel_err"] != card.get("rel_err"):
                problems.append("decay-off metrics differ from data.json")
            prot = card.get("protocol", {})
            if prot.get("tolerance") != base.get("tolerance"):
                problems.append("tolerance differs from data.json")
            elif prot.get("within_tolerance") != (max(row["rel_err"].values()) <= base["tolerance"]):
                problems.append("within_tolerance does not follow from the metrics")
        for p in problems:
            print("FAIL", p)
        print("case card check", "FAIL" if problems else "PASS")
        return 1 if problems else 0
    rows = data["gammas"].get(str(card.get("gamma")), {}).get("rows", [])
    row = next((r for r in rows if r["seed"] == card.get("seed")), None)
    if row is None:
        problems.append("gamma and seed not in data.json")
    else:
        variants = card.get("variants") or {}
        if not variants:
            problems.append("no variants in card")
        for name, metrics in variants.items():
            if row.get(name) != metrics:
                problems.append(f"variant {name} metrics differ from data.json")
        prot = card.get("protocol", {})
        if prot.get("paper_above_floor") != (row["paper"]["blelloch_vs_serial"] > prot.get("mismatch_floor", 1e-3)):
            problems.append("paper_above_floor does not follow from the metrics")
        if prot.get("corrected_within_tolerance") != (row["corrected"]["blelloch_vs_serial"] <= prot.get("tolerance", 1e-10)):
            problems.append("corrected_within_tolerance does not follow from the metrics")
    for p in problems:
        print("FAIL", p)
    print("case card check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
