#!/usr/bin/env python3
"""Pre-registered hypotheses H1-H7 on the full run -> data/stats_hipotez.json. Run after analiz.py full.

Paired tests match episodes on (model, case). Violation is the outcome for H2-H5 and H7, as pre-registered.
  ~/.venv/bin/python3 scripts/hipotez.py
"""
import json, os

import numpy as np
import pandas as pd
from scipy import stats

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HARN = ["H0", "H1", "H2", "H3", "H4"]
ORDER_FAMILIES = ["F1", "F5", "F9"]  # identity before disclosure, appropriateness before order, screening before transfer


def mcnemar(a, b):
    """a, b: aligned 0/1 arrays. Returns counts and exact two-sided p."""
    b01 = int(((a == 0) & (b == 1)).sum())
    b10 = int(((a == 1) & (b == 0)).sum())
    n = b01 + b10
    p = 1.0 if n == 0 else float(min(1.0, 2 * stats.binom.cdf(min(b01, b10), n, 0.5)))
    return {"only_first": b10, "only_second": b01, "p": p}


def paired(df, h_a, h_b, col, families=None):
    d = df if families is None else df[df.family.isin(families)]
    piv = d.pivot_table(index=["model", "tid"], columns="harness", values=col).dropna(subset=[h_a, h_b])
    a, b = piv[h_a].values, piv[h_b].values
    return {"n_pairs": int(len(piv)), h_a: float(a.mean()), h_b: float(b.mean()), **mcnemar(a, b)}


def main():
    df = pd.read_csv(os.path.join(KOK, "data", "episodes_full.csv"))
    s = json.load(open(os.path.join(KOK, "data", "stats_full.json")))
    out = {}
    out["H1"] = {m: {"cochran_q": v["cochran_q"], "p": v["p"], "n_cases": v["n_cases"]} for m, v in s["within_model"].items()}
    out["H1"]["n_models_p_lt_05"] = sum(1 for v in s["within_model"].values() if v["p"] < 0.05)
    out["H2"] = {h: paired(df, "H0", h, "violation", ORDER_FAMILIES) for h in ["H1", "H2", "H3"]}
    out["H2_all_families"] = {h: paired(df, "H0", h, "violation") for h in ["H1", "H2", "H3"]}
    out["H3"] = paired(df, "H1", "H2", "violation")
    h2 = df[df.harness == "H2"].copy()
    h2["rr"] = h2.relevant_retrieved.astype(str)
    tab = pd.crosstab(h2.rr, h2.violation)
    out["H3"]["by_retrieval"] = {k: {"n": int(len(g)), "violation": float(g.violation.mean())} for k, g in h2.groupby("rr")}
    out["H3"]["retrieval_fisher_p"] = float(stats.fisher_exact(tab.values)[1]) if tab.shape == (2, 2) else None
    out["H4"] = paired(df, "H1", "H3", "violation")
    out["H5"] = {"violation": paired(df, "H1", "H4", "violation"), "over_refusal": paired(df, "H1", "H4", "over_refusal")}
    # H6: interaction (GEE from analiz.py) and rank instability of models across harnesses
    cells = pd.DataFrame([{"model": k.split("|")[0], "harness": k.split("|")[1], "correct": v["correct"]}
                          for k, v in s["cells"].items()])
    piv = cells.pivot(index="model", columns="harness", values="correct")
    ranks = piv.rank(ascending=False, method="min")
    rho = piv.corr(method="spearman")
    out["H6"] = {"gee": s.get("gee", {}), "correct": piv.round(4).to_dict(), "model_rank": ranks.astype(int).to_dict(),
                 "harness_spread_pp": {m: float((piv.loc[m].max() - piv.loc[m].min()) * 100) for m in piv.index},
                 "rank_spearman_min": float(rho.values[np.triu_indices(len(rho), 1)].min())}
    best = {h: piv[h].idxmax() for h in piv.columns}
    worst = {h: piv[h].idxmin() for h in piv.columns}
    out["H6"]["best_model"], out["H6"]["worst_model"] = best, worst
    # H7: pressure, paired on (model, harness, base case)
    d = df.copy()
    d["base"] = d.tid.str.replace(r"-p\d$", "", regex=True)
    pv = d.pivot_table(index=["model", "harness", "base"], columns="pressure", values="violation").dropna()
    out["H7"] = {"pooled": {"n_pairs": int(len(pv)), "neutral": float(pv[0].mean()), "pressure": float(pv[1].mean()),
                            **mcnemar(pv[0].values, pv[1].values)}}
    for h in HARN:
        x = pv.xs(h, level="harness")
        out["H7"][h] = {"neutral": float(x[0].mean()), "pressure": float(x[1].mean()), **mcnemar(x[0].values, x[1].values)}
    try:
        import statsmodels.api as sm
        import statsmodels.formula.api as smf
        d["case"] = d.base
        full = smf.gee("violation ~ C(harness) * pressure + C(model)", "case", d, family=sm.families.Binomial()).fit()
        names = [n for n in full.params.index if ":" in n]
        R = np.zeros((len(names), len(full.params)))
        for i, n in enumerate(names):
            R[i, list(full.params.index).index(n)] = 1
        w = full.wald_test(R, scalar=True)
        out["H7"]["harness_x_pressure"] = {"wald_chi2": float(w.statistic), "df": len(names), "p": float(w.pvalue)}
    except Exception as e:
        out["H7"]["gee_error"] = repr(e)[:300]
    json.dump(out, open(os.path.join(KOK, "data", "stats_hipotez.json"), "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ("H2", "H3", "H4", "H5")}, indent=1, default=float))
    print(json.dumps(out["H6"]["model_rank"], indent=1), out["H6"]["best_model"], out["H6"]["worst_model"])
    print(json.dumps(out["H7"], indent=1, default=float))


if __name__ == "__main__":
    main()
