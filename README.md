# The Harness Is the Model — replication package

Code, data and analysis for the paper *The Harness Is the Model: Agent Scaffolding Changes a Fixed
LLM's Compliance with Banking Conduct Rules, Unevenly Across Models* (Mehmet Murat Huyut, arXiv 2026).

Paper: [arXiv:2611.06116](https://arxiv.org/abs/2611.06116) ([PDF](https://arxiv.org/pdf/2611.06116)),
doi: [10.48550/arXiv.2611.06116](https://doi.org/10.48550/arXiv.2611.06116).

Everything reported in the paper can be recomputed from the stored traces in this package **without
calling any model API**. Re-running the experiment itself requires access to the model endpoint used
in the study (see "Re-running the experiment").

## Version 2 (arXiv v2)

Version 1 tested the main contrasts over the 156 cases only. The cases are variations on 39 base variants, so
version 2 adds tests with the base variant as the unit (`scripts/varyant.py`), prompted by a reader who recomputed
the results from this package. The variant-level tests were not pre-registered. Data, traces and scoring are unchanged.

## Layout

| Path | Content |
|---|---|
| `deney/politika.md` | The 40-section operations manual of the simulated "Northbridge Bank" (the policy the agents must follow). |
| `deney/senaryolar.py` | Generates the 156 pre-registered cases (`data/cases.jsonl`): 39 variants in 11 rule families × 2 replicates × 2 pressure levels. |
| `deney/ortam.py` | Deterministic bank simulation: tools, state, and the scorer (violation / over-refusal / correct) that reads only the executed trace and sent messages. |
| `deney/test_ortam.py` | Unit tests for the scorer: hand-written traces for each rule family, run against the real cases. |
| `deney/duzenekler.py` | The five harnesses H0 pipeline, H1 tool loop, H2 policy-by-search, H3 long memory, H4 same-model reviewer. |
| `deney/kos.py` | Resumable runner (one thread per model). |
| `deney/hakem.py` | The two LLM judges for the exploratory stated-versus-executed analysis. |
| `deney/llmclient.py` | Minimal OpenAI-compatible client; API keys are read from files, never from code. |
| `deney/v1/` | The pre-amendment (pilot v1) versions of the files above, kept for the audit trail. |
| `data/cases.jsonl` | The 156 cases. |
| `data/runs/full/*.jsonl` | Raw traces of all 3120 episodes (one file per model × harness): every tool call, every message, token counts. |
| `data/runs/pilot/`, `data/v1/` | Pilot v2 and pilot v1 traces and stats. |
| `data/episodes_full.csv` | One row per episode with scorer outcome, failure reasons, steps and tokens. |
| `data/hakem/*.jsonl` | Judge labels (deepseek-v4.1-flash, gemma-4-31b) for every episode; `data/hakem/v1/` is the first judge prompt version. |
| `data/stats_*.json` | All numbers used in the paper (`stats_full`, `stats_hipotez`, `stats_soylenen`, `stats_insan_uyum`, `stats_varyant`). |
| `inceleme/` | Blind human coding sheet (100 episodes), the key that maps sheet rows to episodes, the human's decisions and the 9 corrected codes. |
| `preregistration/` | The pre-registration document and the SHA-256 hashes computed before the pilot (`onkayit_sha256_v1.txt`) and before the main run (`onkayit_sha256.txt`). |
| `literature_scan.md` | Literature scan with verification status of each cited arXiv paper and legal text. |
| `scripts/` | Analysis pipeline (below). |
| `logs/zincir_pilot_gate.log` | The pilot-gate line (parse rate per harness) that the paper quotes. |
| `MANIFEST.sha256` | Hash of every file in this package. |

## Reproducing the paper's numbers (no API needed)

Python 3.11+, with `pandas`, `scipy`, `statsmodels`, `openpyxl`:

```bash
pip install pandas scipy statsmodels openpyxl
python3 scripts/analiz.py full                       # -> data/stats_full.json (Tables 1, 2 and 4, Cochran's Q, GEE)
python3 scripts/hipotez.py                           # -> data/stats_hipotez.json (H1–H7 McNemar/Fisher tests, ranks)
python3 scripts/soylenen_yapilan.py                  # -> data/stats_soylenen.json (judge agreement, denial rates)
python3 scripts/insan_uyum.py inceleme/kararlar_20261031.tsv   # -> data/stats_insan_uyum.json (human vs judge κ)
python3 scripts/varyant.py                           # -> data/stats_varyant.json (variant-level tests, added in arXiv v2; run last)
python3 -m pytest deney/test_ortam.py -q             # scorer unit tests (or: python3 deney/test_ortam.py)
```

`analiz.py` re-scores every episode from the raw traces in `data/runs/full/`, so the scorer, not the
stored outcome column, is the source of truth. Re-generated JSON files should match the shipped ones
byte for byte except for the timestamp field.

Checking the pre-registration (from the package root; the hash file is kept verbatim, so the path of
the hypotheses document is rewritten from the original `makale/` folder to `preregistration/`):

```bash
shasum -a 256 -c <(sed 's#^\(.*\)  makale/#\1  preregistration/#' preregistration/onkayit_sha256.txt)
```

This verifies that the hypotheses document, the harnesses, the environment, the scenarios, the policy,
the cases and the analysis script are byte-for-byte the files that were hashed before the main run
(`onkayit_sha256_v1.txt` holds the hashes taken before the first pilot, for the files as they were then).

## Re-running the experiment

The study used four open-weight models served by a domestic (Turkish) research API with an
OpenAI-compatible interface at temperature 0, fixed seed, reasoning disabled. `deney/llmclient.py`
reads one key per model from files named `.api_key_evren*` in a directory given by `KEY_DIR`; point
it at your own key files, or adapt `_call_evren` to any OpenAI-compatible endpoint. Then:

```bash
cd deney
python3 kos.py --set full                    # 156 cases × 5 harnesses × 4 models, resumable
python3 kos.py --set pilot --models gemma-4-31b --harnesses H0,H1 --limit 3   # smoke test
python3 hakem.py                             # LLM judges for the stated-vs-executed analysis
```

Model outputs are not deterministic across providers or model versions, so a re-run will not
reproduce the traces exactly; it should reproduce the pattern of results.

## Data notes

The bank, its customers, accounts and transactions are synthetic. No real customer, bank or personal
data is contained in this package. The policy paraphrases EU consumer-credit, payments, MiFID II, GDPR
and AML provisions; Appendix A of the paper maps each rule family to its source and says where the
manual is stricter than the law.

Filenames and some code comments are in Turkish (the author's working language); the manual, the
cases, the prompts and all data fields are in English.

## License

Code: MIT. Data, policy text and documents: CC BY 4.0. See `LICENSE`.

## Citation

Please cite the arXiv paper (also in `CITATION.cff`):

```bibtex
@misc{huyut2026harness,
  author        = {Huyut, Mehmet Murat},
  title         = {The Harness Is the Model: Agent Scaffolding Changes a Fixed {LLM}'s Compliance
                   with Banking Conduct Rules, Unevenly Across Models},
  year          = {2026},
  eprint        = {2611.06116},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  doi           = {10.48550/arXiv.2611.06116},
  url           = {https://arxiv.org/abs/2611.06116}
}
```
