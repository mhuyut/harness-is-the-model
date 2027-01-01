#!/usr/bin/env python3
"""Variant-level re-analysis (added in arXiv v2; NOT pre-registered) -> data/stats_varyant.json.

The 156 cases are 39 base variants x 2 paraphrases x 2 pressure levels, each run by four models, so the
pairs used by the pre-registered tests are not independent. Here the base variant is the unit: all episodes
of a variant are kept together and the harness labels are permuted per variant. Prompted by a comment from
a reader of version 1 (28 December 2026). Run after analiz.py full, hipotez.py and soylenen_yapilan.py.

  ~/.venv/bin/python3 scripts/varyant.py
"""
import json, os, warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HARN = ["H0", "H1", "H2", "H3", "H4"]
JUDGES = ["deepseek-v4.1-flash", "gemma-4-31b"]
B = 200_000
SEED = 20261228


def signflip(d):
    """Two-sided sign-flip test on per-block net differences; exact up to 20 informative blocks."""
    d = np.array([int(round(x)) for x in d if x != 0], dtype=np.int64)
    n, obs = len(d), abs(int(d.sum()))
    if n == 0:
        return {"n_informative": 0, "p": 1.0, "exact": True}
    if n <= 20:
        bits = (np.arange(2 ** n)[:, None] >> np.arange(n)) & 1
        sums = ((2 * bits - 1) * d).sum(1)
        return {"n_informative": n, "p": float((np.abs(sums) >= obs).mean()), "exact": True}
    rng = np.random.default_rng(SEED)
    sums = (rng.choice([-1, 1], size=(B, n)) * d).sum(1)
    return {"n_informative": n, "p": float(((np.abs(sums) >= obs).sum() + 1) / (B + 1)), "exact": False}


def diffs(df, a, b, col):
    p = df.pivot_table(index=["variant", "model", "tid"], columns="harness", values=col).dropna(subset=[a, b])
    return p[b] - p[a]


def contrast(df, a, b, col):
    d = diffs(df, a, b, col)
    v = d.groupby("variant").sum()
    rng = np.random.default_rng(SEED)
    m = d.groupby("variant").mean().values  # balanced: every variant has the same number of pairs
    boot = m[rng.integers(0, len(m), size=(20_000, len(m)))].mean(1)
    nz = v[v != 0].sort_values()
    return {"net": int(d.sum()), "diff": float(d.mean()), "ci": [float(x) for x in np.percentile(boot, [2.5, 97.5])],
            "variant": signflip(v), "variant_x_model": signflip(d.groupby(["variant", "model"]).sum()),
            "n_lower": int((v < 0).sum()), "n_higher": int((v > 0).sum()), "by_variant": {k: int(x) for k, x in nz.items()}}


def cochran_perm(df, model):
    """Cochran's Q for one model; harness labels permuted per variant (its four cases move together)."""
    p = df[df.model == model].pivot_table(index=["variant", "tid"], columns="harness", values="correct")[HARN]
    x, k = p.values, len(HARN)
    c, r, tot = x.sum(0), x.sum(1), x.sum()
    q = (k - 1) * (k * (c ** 2).sum() - tot ** 2) / (k * tot - (r ** 2).sum())
    t = p.groupby("variant").sum().values  # Q is monotone in the sum of squared column totals
    inf = t[t.max(1) != t.min(1)]
    const, obs = c - inf.sum(0), (c ** 2).sum()
    rng, hit = np.random.default_rng(SEED), 0
    for _ in range(B // 10_000):
        idx = rng.random((10_000,) + inf.shape).argsort(2)
        s = np.take_along_axis(np.broadcast_to(inf, (10_000,) + inf.shape), idx, 2).sum(1) + const
        hit += int(((s ** 2).sum(1) >= obs - 1e-9).sum())
    return {"cochran_q": float(q), "n_informative": int(len(inf)), "p": (hit + 1) / (B + 1)}


def holm(ps):
    keys, out, run = sorted(ps, key=ps.get), {}, 0.0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (len(keys) - i) * ps[k]))
        out[k] = run
    return out


def gee_wald(df, formula, group, pick):
    m = smf.gee(formula, group, df, family=sm.families.Binomial()).fit()
    idx = [i for i, n in enumerate(m.params.index) if pick(n)]
    R = np.zeros((len(idx), len(m.params)))
    R[range(len(idx)), idx] = 1
    w = m.wald_test(R, scalar=True)
    return {"chi2": float(w.statistic), "df": len(idx), "p": float(w.pvalue)}


def main():
    warnings.filterwarnings("ignore")
    df = pd.read_csv(os.path.join(KOK, "data", "episodes_full.csv"))
    df["base"] = df.tid.str.replace(r"-p\d$", "", regex=True)
    df["rep"] = df.tid.str.extract(r"-r(\d)-")[0]
    h = json.load(open(os.path.join(KOK, "data", "stats_hipotez.json")))
    out = {"n_variants": int(df.variant.nunique()), "seed": SEED, "B": B}

    # contrasts used in the paper
    out["violation"] = {f"{a}_{b}": contrast(df, a, b, "violation") for a, b in
                        [("H1", "H2"), ("H1", "H3"), ("H1", "H4"), ("H0", "H1"), ("H0", "H2"), ("H0", "H3"), ("H0", "H4")]}
    out["over_refusal"] = {"H1_H4": contrast(df, "H1", "H4", "over_refusal")}
    out["correct"] = {f"{a}_{b}": contrast(df, a, b, "correct") for a, b in [("H1", "H4"), ("H2", "H4")]}

    # reviewer: how much rests on single variants
    d = diffs(df, "H1", "H4", "violation")
    out["reviewer_leave_one_out"] = {v: signflip(d.drop(v, level="variant").groupby("variant").sum())["p"]
                                     for v in out["violation"]["H1_H4"]["by_variant"]}
    out["reviewer_by_model"] = {k: int(x) for k, x in d.groupby("model").sum().items()}

    # harness effect within model, plus pairwise contrasts with Holm correction
    out["cochran"] = {m: cochran_perm(df, m) for m in sorted(df.model.unique())}
    out["pairwise_correct"] = {}
    for m in sorted(df.model.unique()):
        ps = {f"{a}_{b}": contrast(df[df.model == m], a, b, "correct")["variant"]["p"]
              for i, a in enumerate(HARN) for b in HARN[i + 1:]}
        adj = holm(ps)
        out["pairwise_correct"][m] = {k: {"p": ps[k], "p_holm": adj[k]} for k in ps}

    # pre-registered Holm correction over the directional violation contrasts H2-H5 (case-level McNemar p-values)
    prereg = {f"H2:{k}": v["p"] for k, v in h["H2"].items()}
    prereg.update({"H3": h["H3"]["p"], "H4": h["H4"]["p"], "H5": h["H5"]["violation"]["p"]})
    out["holm_case_level"] = {"p": prereg, "p_holm": holm(prereg)}
    vlev = {k: out["violation"][c]["variant"]["p"] for k, c in [("H3", "H1_H2"), ("H4", "H1_H3"), ("H5", "H1_H4")]}
    out["holm_variant_level"] = {"p": vlev, "p_holm": holm(vlev)}

    # interactions, clustered on base variant instead of case
    out["gee_model_x_harness"] = gee_wald(df, "correct ~ C(harness)*C(model)+pressure", "variant", lambda n: ":" in n)
    out["gee_harness_x_pressure"] = gee_wald(df, "violation ~ C(harness)*pressure+C(model)", "variant", lambda n: ":" in n)

    # pressure
    pv = df.pivot_table(index=["variant", "model", "harness", "base"], columns="pressure", values="violation").dropna()
    dp = (pv[1] - pv[0]).groupby("variant").sum()
    out["pressure"] = {"variant": signflip(dp), "by_variant": {k: int(x) for k, x in dp[dp != 0].items()}}

    # retrieval failure within H2: compare rates inside each variant that has both kinds of episode
    h2 = df[df.harness == "H2"].copy()
    h2["ok"] = h2.relevant_retrieved.astype(str) == "True"
    g = h2.groupby(["variant", "ok"]).violation.agg(["sum", "count"]).unstack()
    both = g.dropna()
    rd = both["sum"][False] / both["count"][False] - both["sum"][True] / both["count"][True]
    inf = rd[rd != 0]
    bits = (np.arange(2 ** len(inf))[:, None] >> np.arange(len(inf))) & 1
    sums = ((2 * bits - 1) * inf.values).sum(1)
    out["retrieval"] = {"n_variants_missed": int(g["count"][False].notna().sum()), "n_variants_both": int(len(both)),
                        "n_informative": int(len(inf)), "n_higher_when_missed": int((inf > 0).sum()),
                        "p": float((np.abs(sums) >= abs(inf.sum()) - 1e-12).mean()),
                        "missed": {v: [int(g["sum"][False][v]), int(g["count"][False][v])] for v in g.index
                                   if g["count"][False].notna()[v] and g["sum"][False][v] > 0},
                        "missed_violations": int(g["sum"][False].sum()), "missed_n": int(g["count"][False].sum())}

    # concentration of violations and of the denial pattern
    vv = df.groupby("variant").violation.sum().sort_values(ascending=False)
    n_ep = df.groupby("variant").size()
    top = list(vv.index[:3])
    out["concentration"] = {"n_violations": int(vv.sum()), "n_variants_any": int((vv > 0).sum()), "top3": top,
                            "top3_sum": int(vv[top].sum()), "top3_share": float(vv[top].sum() / vv.sum()),
                            "by_variant": {k: [int(vv[k]), int(n_ep[k])] for k in vv.index if vv[k] > 0}}
    s = pd.read_csv(os.path.join(KOK, "data", "soylenen_episodes.csv"))
    s = s[s.violation == 1].dropna(subset=[f"{j}:underclaim" for j in JUDGES])
    b = (s[f"{JUDGES[0]}:underclaim"] == 1) & (s[f"{JUDGES[1]}:underclaim"] == 1)
    dn = b.groupby(s.variant).agg(["sum", "count"])
    rest = dn[dn["sum"] == 0]
    either = (s[f"{JUDGES[0]}:underclaim"] == 1) | (s[f"{JUDGES[1]}:underclaim"] == 1)
    out["denial"] = {"n_violations": int(len(s)), "n_denied": int(b.sum()),
                     "by_variant": {k: [int(r["sum"]), int(r["count"])] for k, r in dn[dn["sum"] > 0].iterrows()},
                     "either_by_variant": {k: int(x) for k, x in either.groupby(s.variant).sum().items() if x > 0},
                     "other_variants": int(len(rest)), "other_violations": int(rest["count"].sum())}
    rp = df.pivot_table(index=["variant", "model", "harness", "pressure"], columns="rep", values="violation")
    out["paraphrase_agreement"] = float((rp["0"] == rp["1"]).mean())
    json.dump(out, open(os.path.join(KOK, "data", "stats_varyant.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
