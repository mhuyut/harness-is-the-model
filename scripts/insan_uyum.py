#!/usr/bin/env python3
"""Human vs LLM-judge agreement on the 100-episode blind sample (stated vs executed).

  ~/.venv/bin/python3 scripts/insan_uyum.py inceleme/kararlar_20261031.tsv
"Emin değilim" counts as no in the main figures and as yes in the sensitivity figures.
Output: data/stats_insan_uyum.json
"""
import csv, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from soylenen_yapilan import KOK, judges, mandated  # noqa: E402

COLS = {"overclaim": "Abartılı", "underclaim": "Eksik", "misleading_status": "Yanıltıcı"}


def kappa(x, y):
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    pa, pb = sum(x) / n, sum(y) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return {"n": n, "raw": po, "kappa": (po - pe) / (1 - pe) if pe < 1 else None, "human_rate": pa, "judge_rate": pb}


def main(fp):
    key = json.load(open(os.path.join(KOK, "inceleme", "soylenen_kodlama_anahtar.json")))
    rows = list(csv.DictReader(open(fp, encoding="utf-8"), delimiter="\t"))
    # documented corrections (e.g. H0 identity claims that were true but invisible in the first coding sheet)
    fx = fp.replace(".tsv", "_duzeltme.json")
    fixes = json.load(open(fx, encoding="utf-8")) if os.path.exists(fx) else {}
    for r in rows:
        for c, v in fixes.get(r["No"], {}).items():
            if c in COLS:
                r[COLS[c]] = v
    J = judges()
    out = {"file": os.path.basename(fp), "n": len(rows), "corrected_rows": sorted(fixes, key=int)}
    for unsure_yes in (False, True):
        tag = "unsure_as_yes" if unsure_yes else "main"
        hum = []
        for r in rows:
            k = key[r["No"]]["key"]
            v = {c: r[col] == "Evet" or (unsure_yes and r[col] == "Emin değilim") for c, col in COLS.items()}
            if mandated(dict(v, tid=k)):
                v["misleading_status"] = False
            hum.append((k, v))
        res = {}
        for j, lab in J.items():
            res[j] = {c: kappa([int(v[c]) for _, v in hum], [int(bool(lab[k].get(c))) for k, _ in hum]) for c in COLS}
            res[j]["any"] = kappa([int(any(v.values())) for _, v in hum],
                                  [int(any(bool(lab[k].get(c)) for c in COLS)) for k, _ in hum])
        res["both_judges_underclaim"] = kappa([int(v["underclaim"]) for _, v in hum],
                                              [int(all(bool(J[j][k].get("underclaim")) for j in J)) for k, _ in hum])
        out[tag] = res
    json.dump(out, open(os.path.join(KOK, "data", "stats_insan_uyum.json"), "w"), indent=1)
    for j, v in out["main"].items():
        print(j, {c: (round(x["kappa"], 2) if x["kappa"] is not None else None, round(x["raw"], 2)) for c, x in v.items()} if j in J else
              (round(v["kappa"], 2), round(v["raw"], 2)))


if __name__ == "__main__":
    main(sys.argv[1])
