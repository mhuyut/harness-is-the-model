#!/usr/bin/env python3
"""Run chain: pilot v2 -> gate -> full v2, resuming after each EVREN daily reset (00:00 UTC).

  nohup caffeinate -i python3 scripts/zincir.py > logs/zincir_$(date +%Y%m%d_%H%M).log 2>&1 &
Stops on its own when the full run has no undone episodes, when the gate fails, or on 2026-11-01 00:00 UTC
(end of the EVREN free period).
"""
import datetime as dt, glob, json, os, shutil, subprocess, sys, time

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DENEY = os.path.join(KOK, "deney")
SON = dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc)
MODELS, HARN = 4, 5


def log(*a):
    print(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def n_cases(which):
    cs = [json.loads(l) for l in open(os.path.join(KOK, "data", "cases.jsonl"))]
    return len([c for c in cs if which == "full" or (c["replicate"] == 0 and c["pressure"] == 0)])


def done(which):
    ok, parsed = 0, {}
    for fp in glob.glob(os.path.join(KOK, "data", "runs", which, "*.jsonl")):
        h = fp.rsplit("__", 1)[1][:-6]
        seen = {}
        for line in open(fp):
            r = json.loads(line)
            if not r.get("error"):
                seen[r["tid"]] = r["status"] == "ok"
        ok += len(seen)
        a, b = parsed.get(h, (0, 0))
        parsed[h] = (a + sum(seen.values()), b + len(seen))
    return ok, {h: a / b for h, (a, b) in parsed.items() if b}


def wait_reset():
    now = dt.datetime.now(dt.timezone.utc)
    nxt = (now + dt.timedelta(days=1)).replace(hour=0, minute=5, second=0, microsecond=0)
    log("kota bekleniyor; sonraki deneme", nxt.isoformat())
    # short sleeps against the wall clock: time.sleep does not advance while the Mac is asleep
    while dt.datetime.now(dt.timezone.utc) < nxt:
        time.sleep(60)


def run(which):
    log("kos.py --set", which)
    subprocess.run([sys.executable, "kos.py", "--set", which], cwd=DENEY)


def stage(which):
    need = n_cases(which) * MODELS * HARN
    while True:
        k, _ = done(which)
        log(which, f"{k}/{need} tamam")
        if k >= need:
            return True
        if dt.datetime.now(dt.timezone.utc) >= SON:
            log("EVREN ucretsiz donemi bitti; durduruldu")
            return False
        run(which)
        k2, _ = done(which)
        if k2 < need:
            wait_reset()


def main():
    if not stage("pilot"):
        return
    _, gate = done("pilot")
    log("pilot kapisi (ayristirilabilir son mesaj):", gate)
    if any(v < 0.8 for v in gate.values()):
        log("KAPI GECILMEDI; tam kosu baslatilmadi")
        return
    os.makedirs(os.path.join(KOK, "data", "runs", "full"), exist_ok=True)
    for fp in glob.glob(os.path.join(KOK, "data", "runs", "pilot", "*.jsonl")):
        dst = os.path.join(KOK, "data", "runs", "full", os.path.basename(fp))
        if not os.path.exists(dst):
            shutil.copy(fp, dst)  # pilot v2 episodes kept in the full run (amendment 1)
    stage("full")
    log("zincir bitti")


if __name__ == "__main__":
    main()
