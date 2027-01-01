#!/usr/bin/env python3
"""Build the public replication package -> replikasyon/ (ready for `git init` + push, or a Zenodo zip).

  ~/.venv/bin/python3 scripts/replikasyon_paketle.py

What goes in: experiment code (deney/), analysis scripts (scripts/), all data needed to reproduce
every number in the paper (cases, episode CSVs, raw traces, judge labels, blind human coding sheet,
stats JSONs), the pre-registration with its SHA-256 hashes, the pilot-gate log line, README, LICENSE.
What stays out: logs with local paths, PIDs, .DS_Store, __pycache__, API-key files, the manuscript
sources (the paper itself is on arXiv), the Turkish working notes.

The script refuses to build if any copied text file looks like it contains an API key or an e-mail
address other than the author's public one.
"""
import os, re, shutil, sys, hashlib

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(KOK, "replikasyon")
PAKET_DIR = os.path.join(KOK, "makale", "replikasyon_paket")  # README.md, LICENSE, .gitignore live here

COPY = [
    ("deney", "deney"),
    ("scripts", "scripts"),
    ("data/cases.jsonl", "data/cases.jsonl"),
    ("data/episodes_full.csv", "data/episodes_full.csv"),
    ("data/episodes_pilot.csv", "data/episodes_pilot.csv"),
    ("data/soylenen_episodes.csv", "data/soylenen_episodes.csv"),
    ("data/stats_full.json", "data/stats_full.json"),
    ("data/stats_pilot.json", "data/stats_pilot.json"),
    ("data/stats_hipotez.json", "data/stats_hipotez.json"),
    ("data/stats_soylenen.json", "data/stats_soylenen.json"),
    ("data/stats_insan_uyum.json", "data/stats_insan_uyum.json"),
    ("data/stats_varyant.json", "data/stats_varyant.json"),
    ("data/runs", "data/runs"),
    ("data/hakem", "data/hakem"),
    ("data/v1", "data/v1"),
    ("inceleme/kararlar_20261031.tsv", "inceleme/kararlar_20261031.tsv"),
    ("inceleme/kararlar_20261031_duzeltme.json", "inceleme/kararlar_20261031_duzeltme.json"),
    ("inceleme/soylenen_kodlama.xlsx", "inceleme/soylenen_kodlama.xlsx"),
    ("inceleme/soylenen_kodlama_anahtar.json", "inceleme/soylenen_kodlama_anahtar.json"),
    ("makale/hipotezler_onkayit.md", "preregistration/hipotezler_onkayit.md"),
    ("makale/onkayit_sha256.txt", "preregistration/onkayit_sha256.txt"),
    ("makale/onkayit_sha256_v1.txt", "preregistration/onkayit_sha256_v1.txt"),
    ("makale/literatur_tarama.md", "literature_scan.md"),
]
SKIP_NAMES = {"__pycache__", ".DS_Store", "kos.pid", "kos_yedek.pid"}
SECRET = re.compile(r"(?<![A-Za-z0-9-])(sk-[A-Za-z0-9_]{20,}|Bearer\s+[A-Za-z0-9._-]{20,}|evren-[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,})")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PUBLIC_EMAILS = {"mhuyut@gmail.com"}


def ignored(path):
    return any(part in SKIP_NAMES or part.startswith(".api_key") for part in path.split(os.sep))


def copy(src, dst):
    if os.path.isdir(src):
        shutil.copytree(src, dst, ignore=lambda d, names: [n for n in names if n in SKIP_NAMES or n.startswith(".api_key")])
    else:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


def scan(root):
    bad = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in files:
            p = os.path.join(d, f)
            if f.endswith((".xlsx", ".pdf", ".png")):
                continue
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if SECRET.search(txt):
                bad.append((p, "possible API key/token"))
            for m in set(EMAIL.findall(txt)):
                if m.lower() not in PUBLIC_EMAILS and not m.endswith(("example.com", "northbridge.example", "northbridgebank.example")):
                    bad.append((p, f"e-mail {m}"))
    return bad


def main():
    git_dir = os.path.join(OUT, ".git")
    keep = os.path.join(KOK, ".replikasyon_git_tmp")
    if os.path.isdir(git_dir):  # the package is a git repository: keep its history across rebuilds
        shutil.move(git_dir, keep)
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    if os.path.isdir(keep):
        shutil.move(keep, git_dir)
    for src, dst in COPY:
        s = os.path.join(KOK, src)
        if not os.path.exists(s):
            sys.exit(f"HATA: eksik dosya {src}")
        copy(s, os.path.join(OUT, dst))
    # pilot-gate line (render.py reads it from logs/zincir_*.log; keep only that line, no local paths)
    gate = None
    for f in sorted(os.listdir(os.path.join(KOK, "logs"))):
        if f.startswith("zincir_"):
            for line in open(os.path.join(KOK, "logs", f)):
                if "pilot kapisi" in line:
                    gate = line.strip()
    if gate:
        os.makedirs(os.path.join(OUT, "logs"), exist_ok=True)
        open(os.path.join(OUT, "logs", "zincir_pilot_gate.log"), "w").write(gate + "\n")
    for name in ("README.md", "LICENSE", ".gitignore", "CITATION.cff"):
        copy(os.path.join(PAKET_DIR, name), os.path.join(OUT, name))
    bad = scan(OUT)  # .git is skipped: scan() walks files, and git objects are not text
    if bad:
        for p, why in bad:
            print("SORUN:", p, why)
        shutil.rmtree(OUT)
        sys.exit("HATA: paket gizli bilgi içeriyor olabilir; silindi.")
    # manifest with hashes
    rows = []
    for d, dirs, files in os.walk(OUT):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in sorted(files):
            if f == "MANIFEST.sha256":
                continue
            p = os.path.join(d, f)
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            rows.append(f"{h}  {os.path.relpath(p, OUT)}")
    open(os.path.join(OUT, "MANIFEST.sha256"), "w").write("\n".join(sorted(rows, key=lambda r: r.split('  ', 1)[1])) + "\n")
    total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
    print(f"tamam: {OUT} ({len(rows)} dosya, {total / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
