"""Independent validator for results/extension/. Rebuilds every instance from PROTOCOL.md definitions in NumPy.

Does not import src/hla.py or scripts/. Writes results/extension-validation.json (refuses to overwrite).
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUMMARY = "results/extension/summary.json"
PROGRESS = "results/extension/progress.jsonl"
OUT = "results/extension-validation.json"
SEEDS = list(range(1000, 1020))
GAMMAS = ["0.9", "0.5", "0.99"]
VARIANTS = ["paper", "serial_matched", "corrected"]
N, D, DV = 64, 16, 8
FLOOR, EXACT = 1e-3, 1e-10
RECOMPUTED_FIELDS = ["blelloch_vs_serial", "left_fold_vs_serial", "serial_vs_dense_ref", "blelloch_vs_dense_ref"]
# (exponent of rho_B on G_A, rho_B on the cross-term, G_t decay, gamma on the serial cross-term)
OPS = {"paper": (1, True, 1, False), "serial_matched": (1, False, 1, False), "corrected": (2, True, 2, True)}


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def inputs(seed):
    rng = np.random.default_rng(seed)
    q = rng.standard_normal((N, D)) / np.sqrt(D)
    k = rng.standard_normal((N, D)) / np.sqrt(D)
    v = rng.standard_normal((N, DV))
    return q, k, v


def rel_err(x, ref):
    return float(np.max(np.linalg.norm(x - ref, axis=1)) / np.max(np.linalg.norm(ref, axis=1)))


def out(q_t, s, c, g):
    return q_t @ (s @ c - g)


def serial(q, k, v, gamma, var):
    gp, _, _, cross_gamma = OPS[var]
    s, c, g = np.zeros((D, D)), np.zeros((D, DV)), np.zeros((D, DV))
    res = []
    for t in range(N):
        kk = np.outer(k[t], k[t])
        g = gamma ** gp * g + (gamma if cross_gamma else 1.0) * kk @ c
        s = gamma * s + kk
        c = gamma * c + np.outer(q[t], v[t])
        res.append(out(q[t], s, c, g))
    return np.array(res)


def combine(a, b, var):
    gp, cross_rho, _, _ = OPS[var]
    ra, sa, ca, ga = a
    rb, sb, cb, gb = b
    cross = sb @ (rb * ca) if cross_rho else sb @ ca
    return (ra * rb, rb * sa + sb, rb * ca + cb, rb ** gp * ga + gb + cross)


def tokens(q, k, v, gamma):
    return [(gamma, np.outer(k[t], k[t]), np.outer(q[t], v[t]), np.zeros((D, DV))) for t in range(N)]


def identity():
    return (1.0, np.zeros((D, D)), np.zeros((D, DV)), np.zeros((D, DV)))


def blelloch(q, k, v, gamma, var):
    x = tokens(q, k, v, gamma)
    a = list(x)
    step = 1
    while step < N:
        for i in range(2 * step - 1, N, 2 * step):
            a[i] = combine(a[i - step], a[i], var)
        step *= 2
    a[N - 1] = identity()
    step = N // 2
    while step >= 1:
        for i in range(2 * step - 1, N, 2 * step):
            left = a[i - step]
            a[i - step] = a[i]
            a[i] = combine(a[i], left, var)
        step //= 2
    res = []
    for t in range(N):
        st = combine(a[t], x[t], var)
        res.append(out(q[t], st[1], st[2], st[3]))
    return np.array(res)


def left_fold(q, k, v, gamma, var):
    st = identity()
    res = []
    for t, tok in enumerate(tokens(q, k, v, gamma)):
        st = combine(st, tok, var)
        res.append(out(q[t], st[1], st[2], st[3]))
    return np.array(res)


def dense(q, k, v, gamma):
    res = []
    for t in range(N):
        acc = np.zeros(DV)
        for j in range(t + 1):
            kq = (q[t] @ k[: j + 1].T) * (k[: j + 1] @ q[j])
            w = gamma ** (2 * t - np.arange(j + 1) - j)
            acc += np.sum(w * kq) * v[j]
        res.append(acc)
    return np.array(res)


def recompute():
    table = {}
    for gs in GAMMAS:
        gamma = float(gs)
        for seed in SEEDS:
            q, k, v = inputs(seed)
            ref = dense(q, k, v, gamma)
            for var in VARIANTS:
                ser, ble = serial(q, k, v, gamma, var), blelloch(q, k, v, gamma, var)
                table[(gs, seed, var)] = {
                    "blelloch_vs_serial": rel_err(ble, ser),
                    "left_fold_vs_serial": rel_err(left_fold(q, k, v, gamma, var), ser),
                    "serial_vs_dense_ref": rel_err(ser, ref),
                    "blelloch_vs_dense_ref": rel_err(ble, ref),
                }
    return table


def classify(rows):
    paper = [r["paper"]["blelloch_vs_serial"] for r in rows]
    corr = [r["corrected"]["blelloch_vs_serial"] for r in rows]
    if all(p > FLOOR for p in paper) and all(c <= EXACT for c in corr):
        return "H1"
    if all(p <= EXACT for p in paper):
        return "H0"
    if all(c > EXACT for c in corr):
        return "H2"
    return "inconclusive"


def close(a, b):
    """PROTOCOL.md rerun tolerance: 1e-12 absolute at roundoff, 1e-9 relative above 1e-6."""
    if max(abs(a), abs(b)) > 1e-6:
        return abs(a - b) <= 1e-9 * max(abs(a), abs(b))
    return abs(a - b) <= 1e-12


def check(summary, progress, table):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("cohort is seeds 1000 to 1019", summary.get("seeds") == SEEDS and summary.get("cohort") == "evaluation")
    add("shape n=64 d=16 dv=8", (summary.get("n"), summary.get("d"), summary.get("dv")) == (N, D, DV))
    add("primary gamma 0.9", summary.get("primary_gamma") == 0.9)
    add("gamma set", sorted(summary.get("by_gamma", {})) == sorted(GAMMAS))
    exp_order = [(float(g), s) for g in GAMMAS for s in SEEDS]
    got_order = [(r["gamma"], r["seed"]) for r in progress]
    add("progress.jsonl has 60 rows in run order", got_order == exp_order, f"{len(progress)} rows")
    flat = [r for g in GAMMAS for r in summary["by_gamma"].get(g, {}).get("rows", [])]
    add("progress rows identical to summary rows", flat == progress)
    for g in GAMMAS:
        rows = summary["by_gamma"].get(g, {}).get("rows", [])
        add(f"gamma {g}: rows are seeds 1000 to 1019 in order",
            [r["seed"] for r in rows] == SEEDS and all(r["gamma"] == float(g) for r in rows))
    worst, bad = 0.0, []
    for r in progress:
        for var in VARIANTS:
            for f in RECOMPUTED_FIELDS:
                ours = table.get((str(r["gamma"]), r["seed"], var), {}).get(f)
                got = r[var][f]
                if ours is None or not close(got, ours):
                    bad.append(f"{r['gamma']}/{r['seed']}/{var}/{f}: stored {got} recomputed {ours}")
                elif max(abs(got), abs(ours)) > 1e-6:
                    worst = max(worst, abs(got - ours) / max(abs(got), abs(ours)))
    add("every recomputed value within the protocol tolerance", not bad,
        f"{len(progress) * 3 * len(RECOMPUTED_FIELDS) - len(bad)} of {len(progress) * 3 * len(RECOMPUTED_FIELDS)} match; worst relative difference above 1e-6: {worst:.2e}; " + "; ".join(bad[:3]))
    for g in GAMMAS:
        rows = summary["by_gamma"].get(g, {}).get("rows", [])
        rec_rows = [{v: table[(g, s, v)] for v in VARIANTS} for s in SEEDS]
        add(f"gamma {g}: stored verdict equals verdict from stored rows",
            summary["by_gamma"][g].get("verdict") == classify(rows), summary["by_gamma"][g].get("verdict"))
        add(f"gamma {g}: stored verdict equals verdict from recomputed rows",
            summary["by_gamma"][g].get("verdict") == classify(rec_rows))
    add("primary_verdict equals gamma 0.9 verdict", summary.get("primary_verdict") == summary["by_gamma"]["0.9"].get("verdict"))
    prim = summary["by_gamma"]["0.9"]["rows"]
    n_paper = sum(r["paper"]["blelloch_vs_serial"] > FLOOR for r in prim)
    n_corr = sum(r["corrected"]["blelloch_vs_serial"] <= EXACT for r in prim)
    add("primary counts", n_paper == 20 and n_corr == 20, f"paper_err > 1e-3 on {n_paper} of 20; corr_err <= 1e-10 on {n_corr} of 20")
    assoc_ok = all(r["corrected"]["assoc_residual"] < 1e-12 and r["paper"]["assoc_residual"] > 1e-6
                   and r["serial_matched"]["assoc_residual"] > 1e-6 for r in progress)
    add("associativity residuals on the predicted side (stored values, not recomputed)", assoc_ok)
    add("identity: serial_matched left fold equals serial", all(r["serial_matched"]["left_fold_vs_serial"] == 0.0 for r in progress))
    add("identity: serial_matched and paper share the serial form",
        all(r["paper"]["serial_vs_dense_ref"] == r["serial_matched"]["serial_vs_dense_ref"] for r in progress))
    return checks, {"n_paper_above_floor": n_paper, "n_corrected_at_tolerance": n_corr}


def corruptions(summary, progress, table):
    def reorder(s, p):
        rows = s["by_gamma"]["0.9"]["rows"]
        rows[0], rows[1] = rows[1], rows[0]
        p[0], p[1] = p[1], p[0]

    def score(s, p):
        s["by_gamma"]["0.9"]["rows"][4]["corrected"]["blelloch_vs_serial"] = 2e-10
        p[4]["corrected"]["blelloch_vs_serial"] = 2e-10

    def score_small(s, p):
        s["by_gamma"]["0.9"]["rows"][7]["paper"]["blelloch_vs_serial"] *= 1.001
        p[7]["paper"]["blelloch_vs_serial"] *= 1.001

    def membership(s, p):
        s["by_gamma"]["0.9"]["rows"][3]["seed"] = 7
        p[3]["seed"] = 7

    def drop(s, p):
        s["by_gamma"]["0.9"]["rows"].pop()
        p.pop(19)

    def label(s, p):
        s["by_gamma"]["0.9"]["verdict"] = "H0"
        s["primary_verdict"] = "H0"

    tests = []
    for name, fn in [("swap two primary rows", reorder), ("set one corrected error above 1e-10", score),
                     ("scale one paper error by 1.001", score_small), ("replace seed 1003 with dev seed 7", membership),
                     ("drop the last primary instance", drop), ("flip primary verdict H1 to H0", label)]:
        s, p = copy.deepcopy(summary), copy.deepcopy(progress)
        fn(s, p)
        try:
            c, _ = check(s, p, table)
            rejected = not all(x["ok"] for x in c)
        except (KeyError, IndexError, TypeError):
            rejected = True
        tests.append({"name": name, "rejected": rejected})
    return tests


def main():
    if os.path.exists(os.path.join(PKG, OUT)):
        sys.exit(f"refusing to overwrite {OUT}")
    with open(os.path.join(PKG, SUMMARY)) as f:
        summary = json.load(f)
    with open(os.path.join(PKG, PROGRESS)) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    table = recompute()
    checks, counts = check(summary, progress, table)
    tests = corruptions(summary, progress, table)
    prim = [table[("0.9", s, "paper")]["blelloch_vs_serial"] for s in SEEDS]
    corr = [table[("0.9", s, "corrected")]["blelloch_vs_serial"] for s in SEEDS]
    rec = {
        "validator": "validate/validate_extension.py",
        "inputs": {SUMMARY: sha(SUMMARY), PROGRESS: sha(PROGRESS)},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": {
                "verdict": classify([{v: table[("0.9", s, v)] for v in VARIANTS} for s in SEEDS]),
                "paper_err_min": min(prim), "paper_err_max": max(prim),
                "corr_err_min": min(corr), "corr_err_max": max(corr),
            },
            **counts,
        },
        "not_recomputed": ["chunked_w8_vs_blelloch", "assoc_residual (segment draws are not specified in PROTOCOL.md)"],
        "numpy": np.__version__,
    }
    with open(os.path.join(PKG, OUT), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed": [c for c in checks if not c["ok"]],
                      "corruptions": tests, "recomputed": rec["recomputed"]}, indent=1))


if __name__ == "__main__":
    main()
