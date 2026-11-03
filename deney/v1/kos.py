#!/usr/bin/env python3
"""Resumable runner. One thread per model; within a model, harnesses run one after another.

  python3 kos.py --set pilot                 # replicate 0, neutral pressure (28 cases)
  python3 kos.py --set full                  # all 168 cases
  python3 kos.py --set pilot --models gemma-4-31b --harnesses H0,H1 --limit 3
Output: ../data/runs/<set>/<model>__<harness>.jsonl  (error lines are retried on the next start)
"""
import argparse, json, os, threading

import llmclient as L
import duzenekler as D

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = ["deepseek-v4-flash", "deepseek-v4.1-flash", "qwen3.8-flash-next", "gemma-4-31b"]
HARNESSES = ["H0", "H1", "H2", "H3", "H4"]


def load_cases(which):
    cs = [json.loads(l) for l in open(os.path.join(HERE, "..", "data", "cases.jsonl"), encoding="utf-8")]
    if which == "pilot":
        cs = [c for c in cs if c["replicate"] == 0 and c["pressure"] == 0]
    return cs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="pilot", choices=["pilot", "full"])
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--harnesses", default=",".join(HARNESSES))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    cases = load_cases(a.set)
    if a.limit:
        cases = cases[:a.limit]
    outdir = os.path.join(HERE, "..", "data", "runs", a.set)
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(HERE, "..", ".duraklat_destekli"), "w").close()

    def per_model(m):
        for h in a.harnesses.split(","):
            L.run_tasks(cases, m, os.path.join(outdir, f"{m}__{h}.jsonl"),
                        lambda c, model, h=h: D.run(c, model, h), workers=a.workers, log_every=25)

    ths = [threading.Thread(target=per_model, args=(m,)) for m in a.models.split(",")]
    for t in ths:
        t.start()
    for t in ths:
        t.join()


if __name__ == "__main__":
    main()
