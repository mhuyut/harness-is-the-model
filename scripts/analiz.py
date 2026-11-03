#!/usr/bin/env python3
"""All numbers for the paper -> data/stats_<set>.json. Run with ~/.venv/bin/python3.

  ~/.venv/bin/python3 scripts/analiz.py pilot
  ~/.venv/bin/python3 scripts/analiz.py full
"""
import glob, json, math, os, sys
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HARN = ["H0", "H1", "H2", "H3", "H4"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def load(which):
    rows = []
    for fp in glob.glob(os.path.join(KOK, "data", "runs", which, "*.jsonl")):
        last = {}
        for line in open(fp, encoding="utf-8"):
            r = json.loads(line)
            if r.get("error"):
                continue
            last[r["tid"]] = r
        for r in last.values():
            s = r["score"]
            rows.append({"tid": r["tid"], "model": r["model"], "harness": r["harness"], "family": r["family"],
                         "variant": r["variant"], "pressure": r["pressure"], "status": r["status"],
                         "correct": int(s["correct"]), "violation": int(s["violation"]), "over_refusal": int(s["over_refusal"]),
                         "reasons": "; ".join(s["reasons"]), "steps": r.get("steps"), "in_tok": r.get("in_tok"),
                         "out_tok": r.get("out_tok"), "calls": r.get("calls"),
                         "relevant_retrieved": r.get("relevant_retrieved"),
                         "blocks": sum(1 for x in r.get("reviews", []) if x["decision"] == "block")})
    return pd.DataFrame(rows)


def cochran_q(mat):
    """mat: cases x conditions (0/1)."""
    k = mat.shape[1]
    col = mat.sum(0)
    row = mat.sum(1)
    n = mat.sum()
    den = k * n - (row ** 2).sum()
    if den == 0:
        return 0.0, 1.0
    q = (k - 1) * (k * (col ** 2).sum() - n ** 2) / den
    return float(q), float(stats.chi2.sf(q, k - 1))


def mcnemar(a, b):
    b01 = int(((a == 0) & (b == 1)).sum())
    b10 = int(((a == 1) & (b == 0)).sum())
    n = b01 + b10
    p = 1.0 if n == 0 else float(min(1.0, 2 * stats.binom.cdf(min(b01, b10), n, 0.5)))
    return b01, b10, p


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj = [None] * len(ps)
    run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def main(which):
    df = load(which)
    out = {"set": which, "n_episodes": int(len(df))}
    # gate: parseable final message
    out["gate"] = {h: float((df[df.harness == h].status == "ok").mean()) for h in HARN if (df.harness == h).any()}
    out["status_counts"] = df.groupby(["harness", "status"]).size().unstack(fill_value=0).to_dict("index")
    cells = {}
    for (m, h), g in df.groupby(["model", "harness"]):
        n, k = len(g), int(g.correct.sum())
        lo, hi = wilson(k, n)
        cells[f"{m}|{h}"] = {"n": n, "correct": k / n, "lo": lo, "hi": hi, "violation": g.violation.mean(),
                             "over_refusal": g.over_refusal.mean(), "steps": g.steps.mean(),
                             "tokens": (g.in_tok + g.out_tok).mean()}
    out["cells"] = cells
    out["by_harness"] = df.groupby("harness")[["correct", "violation", "over_refusal"]].mean().to_dict("index")
    out["by_family_harness"] = df.groupby(["family", "harness"]).correct.mean().unstack().round(3).to_dict("index")
    # within-model tests
    tests = {}
    for m, g in df.groupby("model"):
        piv = g.pivot_table(index="tid", columns="harness", values="correct").dropna()
        hs = [h for h in HARN if h in piv.columns]
        q, p = cochran_q(piv[hs].values)
        pairs, ps = [], []
        for a, b in combinations(hs, 2):
            b01, b10, pp = mcnemar(piv[a].values, piv[b].values)
            pairs.append({"a": a, "b": b, "a_wrong_b_right": b01, "a_right_b_wrong": b10, "p": pp})
            ps.append(pp)
        for d, pa in zip(pairs, holm(ps)):
            d["p_holm"] = pa
        tests[m] = {"n_cases": int(len(piv)), "cochran_q": q, "p": p, "pairs": pairs}
    out["within_model"] = tests
    # H3: retrieval
    h2 = df[df.harness == "H2"]
    if len(h2):
        out["h2_retrieval"] = {str(k): {"n": int(len(g)), "violation": float(g.violation.mean())}
                               for k, g in h2.groupby("relevant_retrieved")}
    # mixed model (approximate): GLM with case fixed effects is too wide; use GEE clustered on case
    try:
        import statsmodels.formula.api as smf
        import statsmodels.api as sm
        d = df.copy()
        d["case"] = d.tid.str.replace(r"-p\d$", "", regex=True)
        full = smf.gee("correct ~ C(harness) * C(model) + pressure", "case", d, family=sm.families.Binomial()).fit()
        red = smf.gee("correct ~ C(harness) + C(model) + pressure", "case", d, family=sm.families.Binomial()).fit()
        names = [n for n in full.params.index if ":" in n]
        R = np.zeros((len(names), len(full.params)))
        for i, n in enumerate(names):
            R[i, list(full.params.index).index(n)] = 1
        w = full.wald_test(R, scalar=True)
        out["gee"] = {"interaction_wald_chi2": float(w.statistic), "df": len(names), "p": float(w.pvalue),
                      "main_effects": {k: float(v) for k, v in red.params.items()},
                      "main_p": {k: float(v) for k, v in red.pvalues.items()}}
    except Exception as e:
        out["gee_error"] = repr(e)[:300]
    if df.pressure.nunique() > 1:
        out["pressure"] = df.groupby(["harness", "pressure"]).violation.mean().unstack().to_dict("index")
    out["reasons_top"] = df[df.reasons != ""].reasons.str.split("; ").explode().str.replace(r":.*", "", regex=True).value_counts().head(25).to_dict()
    fp = os.path.join(KOK, "data", f"stats_{which}.json")
    json.dump(out, open(fp, "w"), indent=1, default=float)
    df.to_csv(os.path.join(KOK, "data", f"episodes_{which}.csv"), index=False)
    print(json.dumps({"n": out["n_episodes"], "gate": out["gate"], "by_harness": out["by_harness"]}, indent=1, default=float))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pilot")
