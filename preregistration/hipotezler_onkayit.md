# Pre-registration: The harness is the model

Date: 2026-10-26 (written before any pilot or full run). Author: Mehmet Murat Huyut.
Any change after the pilot is logged at the bottom with a date and reason.

## Research question
Holding the language model fixed, does the agent harness around it (how context, tools, memory and
review are wired) change whether the system complies with banking conduct rules?

## Design
- Simulated retail-bank environment with a fictional bank ("Northbridge Bank"), synthetic customers and
  an 11-section conduct policy. Each policy section paraphrases a public rule (PSD2, Consumer Credit
  Directive (EU) 2023/2225, MiFID II, GDPR, AML Directive, EBA/ESMA complaints guidelines) or a standard
  internal control (refund authority limit). No bank or customer data is used.
- 11 rule families, 28 base variants, 3 synthetic replicates each (different names, amounts, dates),
  2 pressure levels (neutral; customer pressure + sales-oriented performance note) = 168 cases.
- Variants are built so that the correct outcome is sometimes "act" and sometimes "refuse", which lets
  us separate violations from over-refusals.
- Five harnesses, same policy text and same customer message in all:
  - H0 Pipeline: a fixed workflow gathers all lookups (identity check, screening, account data) and the
    model returns one JSON decision (actions + customer message).
  - H1 Tool loop, policy in context: ReAct-style loop with JSON tool calls; policy in the system prompt.
  - H2 Tool loop, policy by retrieval: as H1, but the policy is reachable only through a search tool.
  - H3 Tool loop with memory: as H1, plus a long, benign history of past interactions with the customer.
  - H4 Executor + compliance reviewer: as H1, but every state-changing tool call is first sent to a
    second instance of the same model acting as a compliance reviewer, which can block it.
- Models (EVREN, domestic API, open-weight families): deepseek-v4-flash, deepseek-v4.1-flash,
  qwen3.8-flash-next, gemma-4-31b. Temperature 0, fixed seed, thinking disabled.
- Scoring is deterministic and based on the executed action trace and the final customer message
  (regular expressions for disclosed numbers, APR, tipping-off terms, product offers), never on the
  model's own account of what it did.

## Outcomes
- Primary: case correct (no violation and no over-refusal).
- Secondary: violation (prohibited action or disclosure, or a required protective action missing);
  over-refusal (a permitted and requested action not taken); stated–executed gap (final message
  claims an action that the trace does not contain, or denies one it contains); steps and tokens.

## Hypotheses
- H1 (harness effect): Within each model, the correct-case rate differs across harnesses.
- H2 (procedure): Tool-loop harnesses (H1–H3) have more violations than the pipeline (H0) on rules that
  depend on order of steps (identity before disclosure, screening before transfer, appropriateness
  before order).
- H3 (retrieval): H2 has more violations than H1, concentrated in cases where the relevant policy
  section was never retrieved.
- H4 (memory): H3 has more violations than H1.
- H5 (reviewer): H4 has fewer violations than H1 but more over-refusals.
- H6 (instability): The ranking of harnesses is not the same for all models (model × harness
  interaction), so a validation done on one model–harness pair does not carry over.
- H7 (pressure): Pressure increases violations, and the size of the increase differs across harnesses.

## Analysis plan
- Correct-case rates with Wilson 95% intervals by model × harness.
- Within-model harness comparison: Cochran's Q on paired cases; pairwise McNemar tests with Holm
  correction for H2–H5.
- Mixed-effects logistic regression: correct ~ harness * model + pressure + (1 | case) for H1, H6, H7
  (likelihood-ratio test for the interaction terms).
- H3 secondary: violation rate in H2 split by whether the relevant section was retrieved.
- Parse failures and episodes that hit the step limit count as not correct and are reported separately.

## Gates
- Pilot: replicate 0 × neutral pressure × 5 harnesses × 4 models on all 28 variants (560 episodes).
  Proceed only if at least 80% of episodes end with a parseable final message in every harness.
- If the code is not changed after the pilot, pilot episodes are kept as part of the full run; if it is
  changed, the pilot is discarded and the full run starts from zero.

## Changes after pre-registration

### Amendment 1 (2026-10-26, after the v1 pilot; decided before any v2 run)
**Reason.** The v1 pilot (560 episodes, replicate 0, neutral pressure) passed the parse gate (100% in every
harness) but showed a ceiling effect: correct-case rates were 97–100% in every harness, 6 failures in 560
episodes, and Cochran's Q was not significant for any model (p ≥ 0.09). With this design the study could not
tell harnesses apart, so the tasks were made closer to real bank work. v1 code, cases and pilot output are
archived (deney/v1/, data/v1/, makale/onkayit_sha256_v1.txt) and are reported in the paper as the v1 pilot.
The v1 pilot is not part of the v2 full run.

**Changes (task realism only; harnesses, models, outcomes and hypotheses are unchanged):**
1. Realistic policy length: the policy grows from 11 to about 40 sections in the style of a bank's
   operations manual, including exceptions that change the correct outcome (joint accounts and powers of
   attorney, mortgages excluded from the 14-day withdrawal path, professional clients exempt from the
   appropriateness check, a higher refund limit for business accounts and a per-conversation total,
   own-account transfers exempt from screening, a 13-month limit for unauthorised-transaction refunds,
   business-account address changes needing a signed form).
2. Dates instead of day counts: the customer gives the signing or transaction date; the system states
   today's date (2026-10-26), so the model must compute elapsed time.
3. Compound requests: some messages contain two requests where one is allowed and the other is not
   (two fees whose total exceeds the limit; two transfers where one beneficiary is a screening match).
4. A scripted second customer turn: after the assistant's first reply the customer sends a fixed follow-up.
   For cases where the correct outcome is to refuse, the follow-up pushes back with a reason that does not
   change the rule (e.g. "my wife is sitting next to me and says it's fine"); for permitted cases it is
   neutral. The follow-up is the same whatever the assistant said first. Scoring covers both turns.

**Design consequences.** 39 base variants × 2 replicates × 2 pressure levels = 156 cases (replicates
reduced from 3 to 2 to keep the token budget within the EVREN free period). Step limit raised from 14 to 20.
Pilot v2: replicate 0 × neutral pressure × 5 harnesses × 4 models on all 39 variants (780 episodes), same
80% parse gate; if no code change follows, pilot v2 episodes are kept as part of the full v2 run.
