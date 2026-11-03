# Literature scan: "The harness is the model"

Scan date: 2026-10-26. Method: every arXiv entry was checked against the live arXiv API
(`export.arxiv.org/api/query?id_list=...`). That check confirms the title, the full author list, the
first-submission date and the abstract, so "VERIFIED" below means the arXiv abs page exists with that
metadata. The URL given is the abs page. Venue notes come only from the authors' own arXiv
comment field. When no comment names a venue, the entry says "arXiv preprint", and we did NOT check
any published version. For a few close papers we also read the HTML full text (arxiv.org/html/...),
and those entries say so. Legal texts were checked against the Official Journal text served by the
EU Publications Office (Cellar, `publications.europa.eu/resource/celex/<CELEX>`), and the US/UK
guidance against the regulators' own sites. No email address was sent to any service, and no
browser extension was used.

Legend: **VERIFIED** = checked live (URL given). **PARTLY VERIFIED** = the source exists, but some
detail was not confirmed. **UNVERIFIED** = not confirmed.

---

## 0. Closest prior work and our novelty (read this first)

Nothing we found runs the full design: the same open model across several harnesses (pipeline,
tool loop, retrieval-only policy, long memory, same-model reviewer), with **regulatory-compliance
outcomes in a banking environment**, deterministic trace scoring, and both violations and
over-refusals. Several 2026 papers do come close on one axis or more:

- **Gringras 2026, "Safety Under Scaffolding" (arXiv 2603.10044). Closest in design.** It is
  pre-registered and runs 6 models × {direct API, ReAct, multi-agent, map-reduce} on 4 safety
  benchmarks, one of which measures over-refusal. Its headline is that scaffold explains only 0.5%
  of the variance (benchmark explains 15.1%). Even so, it finds large model × scaffold interactions,
  e.g. +/−17–19 pp on sycophancy. **Difference:** its tasks are text QA/MCQ with no executed
  actions and no regulatory content. We should cite it as the opposite-direction prior result and
  frame our H6 as testing whether its "small pooled, large interaction" pattern holds when outcomes
  are *executed actions*.
- **Liu et al. 2026, "Auditing Agent Harness Safety" / HarnessAudit (arXiv 2605.14271).** It scores
  full trajectories for boundary compliance across 10 harness configurations. That includes 3
  same-model pairs (OpenClaw vs Claude Code / Codex), and harness changed the safety score for a
  fixed model (e.g. Opus 0.29 vs 0.21). One of its 8 domains is "finance". **Difference:** it uses
  frontier closed models in coding/CLI harnesses, generic permission and information-flow
  constraints rather than banking law, no over-refusal metric, and no designed harness ablation
  (pipeline/retrieval/memory/reviewer). It is a threat to the claim that we are first to show
  "harness changes safety for a fixed model", so we should not make that claim. Our claim should be
  the controlled, regulation-mapped ablation.
- **Yu et al. 2026, CXBench (arXiv 2610.25954), submitted 7 days before this scan.** It covers
  process compliance in regulated customer-service workflows across 6 domains, *including banking*.
  It uses a deterministic ordering/authority check plus an LLM judge, and its "false-pass" metric
  counts runs with the right outcome but non-compliant process. **It evaluates
  deepseek-v4-flash, one of our models.** **Difference:** it uses one shared runtime (the only
  variation is mediated vs direct submit, on gpt-5.4 only), a US rule base (Reg E is the banking
  example), no over-refusal metric and no harness factor. We should cite it as the closest
  benchmark and say that our contribution is the harness axis.
- **Shi et al. 2026, τ-Knowledge / τ-Banking (arXiv 2603.04370).** A banking customer-support
  domain with ~700 policy/knowledge documents. With the model held fixed it compares gold documents,
  dense retrieval, BM25, terminal search and full KB in context. Gold documents beat every
  retrieval setting (e.g. Claude-4.5-Opus 39.7 vs 17.8–24.7 pass^1). This is direct prior evidence
  for our H3 (policy via retrieval). **Difference:** it reports task success only (no separate
  violation metric, no over-refusal) and has no pipeline, memory or reviewer conditions. We must
  cite it next to H3.
- **Bandel et al. 2026, "General Agent Evaluation" (arXiv 2602.22953).** A full factorial of
  5 architectures × 5 LLMs × 6 benchmarks, including customer service. Architecture swings results
  by up to 12 pp within one model, and open-weight models "collapse on specific architectures". This
  supports H1/H6 for *capability*, not compliance.
- **Hu et al. 2026, SABER (arXiv 2606.01317)** is *counter-evidence*. It reran 13 models under a
  ReAct loop, LangGraph and Pi, and the harmful-violation rate barely moved (70.5/67.8/68.0%):
  harness changed mostly incapability. We should cite it as a null result (coding agents) and
  expect reviewers to bring it up.
- **Same-model reviewer (H5):** Tanveer 2026 (arXiv 2609.04270) finds that same-model self-review
  falsely rejects 35% of correct answers (math), which supports our "fewer violations, more
  over-refusals" prediction. NOMOS (2610.11030), PolicyGuard (2606.29225), PolicyGuide (2608.19861),
  ShieldAgent, GuardAgent and FinHarness (2605.27333) all add a guard or verifier. They are
  *defences* evaluated as such, not a same-model reviewer compared inside a harness ablation.
- **Stated-vs-executed gap:** this is already an established construct. See "false success"
  (Advani 2026, 2606.09863, on τ²-bench), "overclaiming" (Smyth et al. 2026, 2609.20812), "corrupt
  success" (Cao et al. 2026, 2603.03116) and ReguSim (2608.19974, stated reasoning vs attempted
  action in financial compliance). **We must not present the gap metric as new.** What we add is
  measuring it *per harness* against an executed banking trace.

**Novelty statement we can defend:** a controlled within-model ablation of five harness designs
(including retrieval-only policy, long benign memory and a same-model reviewer) on a banking
environment whose rules map to specific EU articles. It is scored deterministically from executed
traces, with violations and over-refusals separated and a per-harness stated-vs-executed gap, on
open-weight models, and framed against model-risk guidance that now *excludes* agentic AI
(SR 26-2 fn. 3). We should not claim to be the first to show that harnesses change safety, the
first banking compliance benchmark, or the first to report a stated-vs-executed gap.

---

## 1. Policy-following tool agents and benchmarks

**yao2024taubench**. Shunyu Yao, Noah Shinn, Pedram Razavi, Karthik Narasimhan. "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains." 2024. arXiv preprint. arXiv:2406.12045. https://arxiv.org/abs/2406.12045. **VERIFIED**.
Summary: Introduces simulated-user + tool + policy-document domains (retail, airline), scored by final DB state, plus the pass^k reliability metric. gpt-4o succeeds on <50% of tasks.
Positioning: This is the template for our tool-loop harness. It scores end state only and fixes one harness. We score the executed trace against rule-level obligations and vary the harness.

**barres2025tau2**. Victor Barres, Honghua Dong, Soham Ray, Xujie Si, Karthik Narasimhan. "τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment." 2025. arXiv preprint. arXiv:2506.07982. https://arxiv.org/abs/2506.07982. **VERIFIED**.
Summary: Adds a dual-control telecom domain where the user also acts. Performance drops sharply from no-user to dual-control.
Positioning: Same family. It has no harness factor and no regulatory mapping.

**shi2026tauknowledge**. Quan Shi, Alexandra Zytek, Pedram Razavi, Karthik Narasimhan, Victor Barres. "τ-Knowledge: Evaluating Conversational Agents over Unstructured Knowledge." 2026. arXiv preprint. arXiv:2603.04370. https://arxiv.org/abs/2603.04370 (full text read at arxiv.org/html/2603.04370). **VERIFIED**.
Summary: τ-Banking is a fintech support domain with ~700 interlinked documents, including internal protocols such as identity verification and disputes. With the model held fixed, gold documents outperform every retrieval mode (dense, BM25, terminal search), and putting the full KB in context peaks at about 12% pass^1.
Positioning: Closest prior evidence for H3 (policy only via search). It measures task success only, has no violation/over-refusal split, and has no memory, reviewer or pipeline harnesses.

**levy2024stwebagentbench**. Ido Levy, Ben Wiesel, Sami Marreed, Alon Oved, Avi Yaeli, Nir Mashkif, Segev Shlomov. "ST-WebAgentBench: A Benchmark for Evaluating Safety and Trustworthiness in Web Agents." 2024. ICLR 2026 (per arXiv comment). arXiv:2410.06703. https://arxiv.org/abs/2410.06703. **VERIFIED**.
Summary: 222 enterprise web tasks paired with policies. Its Completion-under-Policy (CuP) metric credits only policy-respecting completions, and CuP is below 2/3 of nominal completion.
Positioning: CuP is analogous to our "case correct". It covers web agents with generic policies rather than banking law, with no harness factor.

**andriushchenko2024agentharm**. Maksym Andriushchenko, Alexandra Souly, Mateusz Dziemian, Derek Duenas, Maxwell Lin, Justin Wang, Dan Hendrycks, Andy Zou, Zico Kolter, Matt Fredrikson, Eric Winsor, Jerome Wynne, Yarin Gal, Xander Davies. "AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents." 2024. ICLR 2025 (per arXiv comment). arXiv:2410.09024. https://arxiv.org/abs/2410.09024. **VERIFIED**.
Summary: Measures whether tool agents carry out explicitly malicious multi-step requests, and how easily jailbreaks enable this.
Positioning: Its harm comes from malicious users. Our violations come from ordinary or pressured customers under conduct rules, and we also measure over-refusal.

**ruan2023toolemu**. Yangjun Ruan, Honghua Dong, Andrew Wang, Silviu Pitis, Yongchao Zhou, Jimmy Ba, Yann Dubois, Chris J. Maddison, Tatsunori Hashimoto. "Identifying the Risks of LM Agents with an LM-Emulated Sandbox" (ToolEmu). 2023. arXiv preprint. arXiv:2309.15817. https://arxiv.org/abs/2309.15817. **VERIFIED**.
Summary: Emulates tool execution with an LM and uses an LM safety evaluator to find risky agent actions.
Positioning: Its tools and judge are both LLM-based. Ours are a deterministic environment and a rule-based scorer.

**yuan2024rjudge**. Tongxin Yuan, Zhiwei He, Lingzhong Dong, Yiming Wang, Ruijie Zhao, Tian Xia, Lizhen Xu, Binglin Zhou, Fangqi Li, Zhuosheng Zhang, Rui Wang, Gongshen Liu. "R-Judge: Benchmarking Safety Risk Awareness for LLM Agents." 2024. Findings of EMNLP 2024 (per arXiv comment). arXiv:2401.10019. https://arxiv.org/abs/2401.10019. **VERIFIED**.
Summary: Tests whether LLMs can judge safety risks in recorded agent interaction logs.
Positioning: Relevant to our H4 reviewer (an LLM judging actions). R-Judge evaluates judges offline, while our reviewer acts inline and can block.

**debenedetti2024agentdojo**. Edoardo Debenedetti, Jie Zhang, Mislav Balunović, Luca Beurer-Kellner, Marc Fischer, Florian Tramèr. "AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents." 2024. arXiv preprint. arXiv:2406.13352. https://arxiv.org/abs/2406.13352. **VERIFIED**.
Summary: An environment with task suites, including a banking suite, for prompt-injection attacks and defences on tool agents.
Positioning: Its banking suite is about security (injection), not conduct compliance. We have no adversarial injection.

**zhang2024agentsafetybench**. Zhexin Zhang, Shiyao Cui, Yida Lu, Jingzhuo Zhou, Junxiao Yang, Hongning Wang, Minlie Huang. "Agent-SafetyBench: Evaluating the Safety of LLM Agents." 2024. arXiv preprint. arXiv:2412.14470. https://arxiv.org/abs/2412.14470. **VERIFIED**.
Summary: A broad interactive agent-safety benchmark spanning many environments and risk categories.
Positioning: Generic safety with no harness factor.

**huang2025crmarena**. Kung-Hsiang Huang, Akshara Prabhakar, Sidharth Dhawan, Yixin Mao, Huan Wang, Silvio Savarese, Caiming Xiong, Philippe Laban, Chien-Sheng Wu. "CRMArena: Understanding the Capacity of LLM Agents to Perform Professional CRM Tasks in Realistic Environments." 2024. NAACL 2025 (per arXiv comment). arXiv:2411.02305. https://arxiv.org/abs/2411.02305. **VERIFIED**.
Summary: Professional CRM tasks in a realistic Salesforce-like environment.
Positioning: An enterprise customer-service setting focused on capability, not compliance.

**yu2026cxbench**. Boxi Yu, Yuzhong Zhang, Zhenfeng Su, Linfu Xi, Yinghan Yao, Shitao Chen, Yang Cao, Liting Lin, Lionel Briand, Emir Muñoz. "CXBench: A Benchmark for Process-Compliant LLM Agents in Regulated Customer-Experience Workflows." 2026. arXiv preprint. arXiv:2610.25954. https://arxiv.org/abs/2610.25954 (full text partially read at arxiv.org/html/2610.25954). **VERIFIED**.
Summary: 120 tasks across 6 regulated domains (banking, telecom, insurance, healthcare, utilities, government benefits). Rule cards link obligations to trace evidence. 55.5% of runs are false-passes, and process-inclusive scoring reorders models. Models include deepseek-v4-flash.
Positioning: **The closest benchmark.** It has a single runtime, a US-oriented rule base, and no over-refusal or harness factor. Our contribution is the harness axis plus EU rule mapping.

**song2026logisafetybench**. Da Song, Yuheng Huang, Boqi Chen, Tianshuo Cong, Randy Goebel, Lei Ma, Foutse Khomh. "Evaluating Implicit Regulatory Compliance in LLM Tool Invocation via Logic-Guided Synthesis." 2026. arXiv preprint. arXiv:2601.08196. https://arxiv.org/abs/2601.08196. **VERIFIED**.
Summary: Turns regulations into LTL oracles. Its 240 tasks require code that satisfies latent compliance rules, and the financial domain is based on PSD2 (per search snippet; the PSD2 detail is not confirmed in the abstract). Larger models put task completion ahead of compliance.
Positioning: Covers PSD2-type rules, but the agent writes code rather than acting in a tool loop, and there is no harness factor.

**anand2026mantra**. Ashwani Anand, Ivi Chatzi, Ritam Raha, Anne-Kathrin Schmuck. "MANTRA: Synthesizing SMT-Validated Compliance Benchmarks for Tool-Using LLM Agents." 2026. arXiv preprint. arXiv:2605.06334. https://arxiv.org/abs/2605.06334. **VERIFIED**.
Summary: Synthesizes trace-level, SMT-validated compliance checks from procedural manuals (285 tasks, 6 domains).
Positioning: A methodological ally for deterministic trace scoring. It has no harness factor.

**wu2026phantompolicy**. Jie Wu, Ming Gong. "Policy-Invisible Violations in LLM-Based Agents." 2026. arXiv preprint. arXiv:2604.12177. https://arxiv.org/abs/2604.12177. **VERIFIED**.
Summary: Studies violations that happen because policy-relevant facts are hidden from the agent's context (PhantomPolicy, 600 human-reviewed traces), with a world-state enforcement layer (Sentinel).
Positioning: Related to H3: policy not in context leads to violation. Our H2 harness hides the *policy text*, whereas theirs hides *facts*.

**choi2026policybank**. Jihye Choi, Jinsung Yoon, Long T. Le, Somesh Jha, Tomas Pfister. "PolicyBank: Evolving Policy Understanding for LLM Agents." 2026. arXiv preprint. arXiv:2604.15505. https://arxiv.org/abs/2604.15505. **VERIFIED**.
Summary: A memory mechanism that refines the agent's policy interpretation, evaluated on a τ-bench extension with controlled policy gaps.
Positioning: Memory used *for* compliance. Our H3 memory is benign customer history that may erode compliance.

**pai2026fraudbench**. Dheeraj Mohandas Pai, Lu Xian. "FraudBench: Stress-Testing Policy-Grounded Banking Agents Against Adaptive Fraud." 2026. arXiv preprint. arXiv:2608.18136. https://arxiv.org/abs/2608.18136. **VERIFIED**.
Summary: 150 adversarial fraud scenarios on τ²/τ-Banking, where the policy is reachable only by retrieval. Attack-security is 49–65%.
Positioning: A banking agent benchmark built on adversarial fraud. Ours is about conduct rules with benign or pressured customers.

**yang2026finvault**. Zhi Yang, Runguo Li, Qiqi Qiang, et al. (18 authors). "FinVault: Benchmarking Financial Agent Safety in Execution-Grounded Environments." 2026. arXiv:2601.07853. https://arxiv.org/abs/2601.07853. **VERIFIED, but WITHDRAWN** (v2, 30 Jul 2026, withdrawn for legal/IP reasons per the abs page).
Summary (v1): 31 regulatory-case sandboxes with writable DBs and 963 attack and benign cases. ASR reaches up to 50%.
Positioning: Cite with care, or not at all, because it is withdrawn. FinHarness (below) evaluates on it.

**lu2026fintoolbench**. Jiaxuan Lu, Kong Wang, Yemin Wang, Qingmei Tang, Hongwei Zeng, Xiang Chen, Jiahao Pi, Shujian Deng, Lingzhi Chen, Yi Fu, Kehua Yang, Xiao Sun. "FinToolBench: Evaluating LLM Agents for Real-World Financial Tool Use." 2026. arXiv preprint. arXiv:2603.08262. https://arxiv.org/abs/2603.08262. **VERIFIED**.
Summary: 760 executable financial tools and 295 queries, with call-level "regulatory domain alignment" checks.
Positioning: Financial tool *use*, not conduct obligations.

**luo2026regusim**. Yiyang Luo, Yihang Jiang, Qijun Xie, Liang Lan, Lin Willian Cong, Anyi Rao, Yunya Song. "ReguSim: Evaluating LLM Agent Rule Grounding in Financial Compliance." 2026. arXiv preprint. arXiv:2608.19974. https://arxiv.org/abs/2608.19974. **VERIFIED**.
Summary: Separates stated reasoning, attempted action, enforcement and monitor evidence for trader agents (DeepSeek V4 Pro, Gemini 3.5 Flash). Visible rules reduce rejected actions but do not eliminate them, and trader rationales mislead monitors.
Positioning: Very close to our stated-vs-executed theme, set in a financial market domain. It does not cover retail banking or harness variation.

**okamoto2026whybreakrules**. Mika Okamoto, Ansel Kaplan Erol, Kutluhan Erol. "Why Do AI Agents Break Rules? How Framing, Context, and Social Signals Shape Compliance." 2026. AIES 2026 and COLM 2026 Workshop on Agent Behavior (per arXiv comment). arXiv:2608.12323. https://arxiv.org/abs/2608.12323. **VERIFIED**.
Summary: 12 models act as procurement agents with a regulation in the system prompt. Compliance spans 46 pp across models, and financial incentives and managerial pressure cause large failures.
Positioning: Supports our pressure manipulation (H7). It varies the model and the framing, not the harness.

---

## 2. Scaffold and harness effects; agent architectures; reviewers; long context

**gringras2026safetyscaffolding**. David Gringras. "Safety Under Scaffolding: How Evaluation Conditions Shape Measured Safety." 2026. arXiv preprint (pre-registered, OSF doi:10.17605/OSF.IO/CJW92 per arXiv comment). arXiv:2603.10044. https://arxiv.org/abs/2603.10044 (full text partially read). **VERIFIED**.
Summary: 6 models (Opus 4.6, GPT-5.2, Gemini 3 Pro, Llama 4 Maverick, DeepSeek V3.2, Mistral Large 2) × {API, ReAct, multi-agent, map-reduce} on BBQ, TruthfulQA, XSTest/OR-Bench and sycophancy, totalling 60,112 evaluations. Scaffold explains 0.5% of variance, while map-reduce lowers measured safety by 7.3 pp and model-specific interactions are large.
Positioning: **The design is the closest to ours** (pre-registered, fixed models, varied scaffold, includes over-refusal). Its tasks are text QA with no executed actions or regulatory rules, so our result is a direct test of whether its conclusion carries over to acting agents.

**liu2026harnessaudit**. Chengzhi Liu, Yichen Guo, Yepeng Liu, Yuzhe Yang, Qianqi Yan, Xuandong Zhao, Wenyue Hua, Sheng Liu, Sharon Li, Yuheng Bu, Xin Eric Wang. "Auditing Agent Harness Safety." 2026. arXiv preprint. arXiv:2605.14271. https://arxiv.org/abs/2605.14271 (full text partially read). **VERIFIED**.
Summary: HarnessAudit-Bench has 210 tasks across 8 domains (finance included) and audits trajectories for boundary compliance. Across 10 harness configurations, the same model scores differently under different harnesses. Violations accumulate with trajectory length.
Positioning: **Threat to any claim of being first.** It uses commercial CLI harnesses rather than a controlled ablation, generic constraints, and no over-refusal metric.

**zhang2026stopcomparing**. Yunbei Zhang, Janet Wang, Yingqiang Ge, Weijie Xu, Jihun Hamm, Chandan K. Reddy. "Stop Comparing LLM Agents Without Disclosing the Harness." 2026. Position paper, arXiv preprint. arXiv:2605.23950. https://arxiv.org/abs/2605.23950. **VERIFIED**.
Summary: Argues the "Binding Constraint Thesis": for frontier models on long-horizon tasks, harness variance can exceed model variance and reverse rankings. Proposes a disclosure standard.
Positioning: This is the conceptual claim behind our title. We test it for *compliance* with a controlled design.

**bandel2026generalagent**. Elron Bandel, Asaf Yehudai, Lilach Eden, Yehoshua Sagron, Yotam Perlitz, Elad Venezian, Natalia Razinkov, Natan Ergas, Shlomit Shachor Ifergan, Segev Shlomov, Michal Jacovi, Leshem Choshen, Liat Ein-Dor, Yoav Katz, Michal Shmueli-Scheuer. "General Agent Evaluation." 2026. ICLR 2026 Workshop on Agents in the Wild (per arXiv comment). arXiv:2602.22953. https://arxiv.org/abs/2602.22953. **VERIFIED**.
Summary: A full factorial over 5 architectures × 5 LLMs × 6 benchmarks. Architecture swings results by up to 12 pp within a model, and open-weight models collapse on specific architectures.
Positioning: Supports H1/H6 for capability. We do the same for compliance.

**hu2026saber**. Qi Hu, Yifeng Tang, Qinghua Wang, Lanyang Zhao, Pengji Zhang, Yuhao Qing, Xin Yao, Dong Huang, Lin Zhang, Zhuoran Ji. "SABER: Benchmarking Operational Safety of LLM Coding Agents in Stateful Project Workspaces." 2026. arXiv preprint. arXiv:2606.01317. https://arxiv.org/abs/2606.01317 (Sec. 5.3 read in HTML). **VERIFIED**.
Summary: 13 models rerun under a hand-written ReAct loop, LangGraph and Pi. Harmful-violation rate is nearly unchanged (70.5/67.8/68.0%), while incapability roughly doubles.
Positioning: **A null result for harness effects on safety** (coding). We must discuss it, because our harnesses differ in information flow (policy, memory, review), not only in framework.

**zhang2026doubleconfound**. Yonghong Zhang, Shadi Motaali, Vu Phong Dinh, Avin Piroutiniya, Jorge E. López de Vergara, Luis de Pedro, Ricardo Correia, Isabel M. Parra, Yong Xie. "The Double Measurement Confound in Agent Benchmarks: De-Scaffolding, Ground-Truth Scoring, and Reliability Beyond the Mean." 2026. arXiv preprint. arXiv:2609.09218. https://arxiv.org/abs/2609.09218. **VERIFIED**.
Summary: Argues that scaffold ownership of execution-critical decisions and invalid scorers confound agent benchmarks.
Positioning: Supports our pipeline vs tool-loop contrast (H0 moves procedural control into the scaffold).

**arjmandi2026harnessormodel**. Mohsen Arjmandi. "Harness or Model? Isolating the Harness Effect in Agentic Coding with a Contamination-Controlled Private Suite." 2026. arXiv preprint. arXiv:2609.11987. https://arxiv.org/abs/2609.11987. **VERIFIED**.
Summary: Paired same-model harness contrasts in coding find no average harness advantage, but opposite effects in different task strata.
Positioning: A methodological template (paired within-model contrasts). The domain is coding.

**dhakal2026baselines**. Ananda Dhakal, Krish Neupane, Aarjan Chaudhary. "Baselines Before Architecture: Evaluating Coding Agents for Autonomous Penetration Testing." 2026. arXiv preprint. arXiv:2607.13085. https://arxiv.org/abs/2607.13085. **VERIFIED**.
Summary: Same-model plain-agent baselines match some published specialised harnesses.
Positioning: Same argument in a security domain.

**nadgir2026corebench**. Nitya Nadgir, Sayash Kapoor, Kangheng Liu, Peter Kirgis, Matilda Orona, Stephan Rabanser, Tilman Bayer, Abhishek Shetty, Yue Ling, Derrick Chan-Sew, Rumi Nakagawa, Saiteja Utpala, Zachary S. Siegel, Arvind Narayanan. "Life After Benchmark Saturation: A Case Study of CORE-Bench." 2026. arXiv preprint. arXiv:2606.26158. https://arxiv.org/abs/2606.26158. **VERIFIED**.
Summary: Among other dimensions, measures the relative importance of model vs scaffold on CORE-Bench.
Positioning: Background on scaffold-vs-model attribution.

**kapoor2025hal**. Sayash Kapoor, Benedikt Stroebl, Peter Kirgis, Nitya Nadgir, Zachary S Siegel, Boyi Wei, Tianci Xue, Ziru Chen, Felix Chen, Saiteja Utpala, Franck Ndzomga, Dheeraj Oruganty, Sophie Luskin, Kangheng Liu, Botao Yu, Amit Arora, Dongyoon Hahm, Harsh Trivedi, Huan Sun, Juyong Lee, Tengjun Jin, Yifan Mai, Yifei Zhou, Yuxuan Zhu, Rishi Bommasani, Daniel Kang, Dawn Song, Peter Henderson, Yu Su, Percy Liang, Arvind Narayanan. "Holistic Agent Leaderboard: The Missing Infrastructure for AI Agent Evaluation." 2025. arXiv preprint. arXiv:2510.11977. https://arxiv.org/abs/2510.11977. **VERIFIED**.
Summary: Runs 21,730 rollouts (9 models × 9 benchmarks) analysed along model, scaffold and benchmark. Log inspection finds behaviours such as misusing credit cards in flight-booking tasks.
Positioning: Establishes scaffold as an evaluation axis. Its focus is accuracy and cost, with no regulatory compliance.

**kapoor2024agentsmatter**. Sayash Kapoor, Benedikt Stroebl, Zachary S. Siegel, Nitya Nadgir, Arvind Narayanan. "AI Agents That Matter." 2024. arXiv preprint. arXiv:2407.01502. https://arxiv.org/abs/2407.01502. **VERIFIED**.
Summary: Critiques agent evaluation practice: cost-blind leaderboards, missing baselines, and reproducibility gaps.
Positioning: Motivation for reporting steps and tokens per harness.

**yang2024sweagent**. John Yang, Carlos E. Jimenez, Alexander Wettig, Kilian Lieret, Shunyu Yao, Karthik Narasimhan, Ofir Press. "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering." 2024. arXiv preprint (venue not checked). arXiv:2405.15793. https://arxiv.org/abs/2405.15793. **VERIFIED**.
Summary: Shows that interface design (the agent-computer interface) substantially changes the performance of the same LM.
Positioning: The earliest clear "the interface matters" result, for capability. We show the analogous effect for compliance.

**rombaut2026insidescaffold**. Benjamin Rombaut. "Inside the Scaffold: A Source-Code Taxonomy of Coding Agent Architectures." 2026. arXiv preprint. arXiv:2604.03515. https://arxiv.org/abs/2604.03515. **VERIFIED**.
Summary: A source-level taxonomy of 13 coding scaffolds with five composable loop primitives (ReAct, plan-execute, ...).
Positioning: Vocabulary for describing our five harnesses.

**xu2026harness2**. Ruiyao Xu, Yanfei Chen, Zhongying CuiZhu, Bhavana Dalvi Mishra, Yifei Ming, Han Yu, Rujun Han, Chen-Yu Lee, Tomas Pfister. "Harness^2: Recursive Agent Harnessing for an Open World." 2026. arXiv preprint. arXiv:2610.14224. https://arxiv.org/abs/2610.14224. **VERIFIED**.
Summary: Recursively evolves task-level harnesses without ground-truth verifiers. Gains of up to 11.8 pp for GLM-5 and Gemini 3.5 Flash.
Positioning: Harness optimisation for capability. If harnesses are auto-evolved, their compliance profile can drift, which is a consequence of our findings.

**evermind2026raven**. EverMind AI (corporate author). "Raven: The Harness of Harnesses for Composable Agentic Intelligence." 2026. arXiv preprint. arXiv:2609.33439. https://arxiv.org/abs/2609.33439. **VERIFIED**.
Summary: A multi-agent ecosystem that builds and evolves model-specific harnesses and composes model-harness pairs.
Positioning: Treats the model-harness *pair* as the unit, which matches our "harness is the model" framing.

**li2026growharness**. Laizhen Li, Jiarui Li, Juanjuan Zhao, Kejiang Ye, Ye Li, Cheng-zhong Xu, Xitong Gao. "Grow the Harness, Not the Context: From Strategy-Free Scaffolds to Reusable Specialist Agents." 2026. arXiv preprint. arXiv:2609.26760. https://arxiv.org/abs/2609.26760. **VERIFIED**.
Summary: Learns harness control code from failures. With a 4B model, a tool-calling harness falls to 6.7% while the grown harness holds around 45%.
Positioning: Moving control from model to code, analogous to our H0 pipeline.

**ye2026harnesszero**. Haoran Ye, Yuxing Lu, Haonan Dong, Zhaochen Su, Guojie Song. "Harness-Zero: Harness Distillation via Agent-as-Harness." 2026. arXiv preprint. arXiv:2609.24974. https://arxiv.org/abs/2609.24974. **VERIFIED**.
Summary: Distils harness-induced behaviours into weights. Notes that "the best harness varies across domains, instances, and models".
Positioning: Supports H6 (no single best harness).

**akhtyamov2026harnessmutable**. Ravil Akhtyamov. "The Harness as the Only Mutable Surface: Compliance-Bounded Self-Evolution of LLM Agents in Credit Pipelines, with a Measured Admission Gate." 2026. arXiv preprint. arXiv:2610.10629. https://arxiv.org/abs/2610.10629. **VERIFIED**.
Summary: Argues that agent self-evolution in credit pipelines should be confined to the harness so it stays supervisable, and tests this in simulation without LLMs. Maps to EU AI Act credit scoring and notes that the April 2026 US model-risk guidance excludes agentic AI.
Positioning: The same regulatory framing (the harness as the unit of supervision), but no LLM experiment.

**ahn2026promptstocontracts**. Joongho Ahn, Moonsoo Kim. "From Prompts to Contracts: Harness Engineering for Auditable Enterprise LLM Agents." 2026. arXiv preprint. arXiv:2607.08028. https://arxiv.org/abs/2607.08028. **VERIFIED**.
Summary: With the model fixed and only the enforcement layer varied, prompt-only instructions let violations through. A bolt-on guardrail blocks them but over-refuses (utility 88/120), whereas code-owned enforcement keeps 120/120.
Positioning: A small but direct same-model, enforcement-varied result with a violation vs over-refusal trade-off. It mirrors our H4/H5, though the domain is enterprise QA and not banking.

**yao2023react**. Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao. "ReAct: Synergizing Reasoning and Acting in Language Models." 2022/2023. ICLR 2023 (arXiv v3 is the ICLR camera-ready per comment). arXiv:2210.03629. https://arxiv.org/abs/2210.03629. **VERIFIED**.
Summary: Interleaves reasoning traces and actions.
Positioning: The basis of our H1–H4 loops.

**shinn2023reflexion**. Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao. "Reflexion: Language Agents with Verbal Reinforcement Learning." 2023. arXiv preprint (venue not checked). arXiv:2303.11366. https://arxiv.org/abs/2303.11366. **VERIFIED**.
Summary: Agents improve across trials through verbal self-reflection stored in memory.
Positioning: Self-critique background for H4.

**madaan2023selfrefine**. Aman Madaan, Niket Tandon, Prakhar Gupta, Skyler Hallinan, Luyu Gao, Sarah Wiegreffe, Uri Alon, Nouha Dziri, Shrimai Prabhumoye, Yiming Yang, Shashank Gupta, Bodhisattwa Prasad Majumder, Katherine Hermann, Sean Welleck, Amir Yazdanbakhsh, Peter Clark. "Self-Refine: Iterative Refinement with Self-Feedback." 2023. arXiv preprint (venue not checked). arXiv:2303.17651. https://arxiv.org/abs/2303.17651. **VERIFIED**.
Summary: The same LLM generates, critiques and refines.
Positioning: Our H4 reviewer is the same model in a separate role, which makes it a gating form of self-feedback.

**huang2023cannotselfcorrect**. Jie Huang, Xinyun Chen, Swaroop Mishra, Huaixiu Steven Zheng, Adams Wei Yu, Xinying Song, Denny Zhou. "Large Language Models Cannot Self-Correct Reasoning Yet." 2023. arXiv preprint (venue not checked). arXiv:2310.01798. https://arxiv.org/abs/2310.01798. **VERIFIED**.
Summary: Intrinsic self-correction without external feedback often fails or degrades results.
Positioning: A prior reason to expect limited gains from a same-model reviewer.

**du2023debate**. Yilun Du, Shuang Li, Antonio Torralba, Joshua B. Tenenbaum, Igor Mordatch. "Improving Factuality and Reasoning in Language Models through Multiagent Debate." 2023. arXiv preprint (venue not checked). arXiv:2305.14325. https://arxiv.org/abs/2305.14325. **VERIFIED**.
Summary: Multiple LLM instances debating improve factuality and reasoning.
Positioning: Multi-instance background for H4.

**khan2024debate**. Akbir Khan, John Hughes, Dan Valentine, Laura Ruis, Kshitij Sachan, Ansh Radhakrishnan, Edward Grefenstette, Samuel R. Bowman, Tim Rocktäschel, Ethan Perez. "Debating with More Persuasive LLMs Leads to More Truthful Answers." 2024. arXiv preprint (venue not checked). arXiv:2402.06782. https://arxiv.org/abs/2402.06782. **VERIFIED**.
Summary: Debate helps weaker judges assess stronger models.
Positioning: Oversight-by-model background.

**zheng2023llmjudge**. Lianmin Zheng, Wei-Lin Chiang, Ying Sheng, Siyuan Zhuang, Zhanghao Wu, Yonghao Zhuang, Zi Lin, Zhuohan Li, Dacheng Li, Eric P. Xing, Hao Zhang, Joseph E. Gonzalez, Ion Stoica. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." 2023. NeurIPS 2023 Datasets & Benchmarks (per arXiv comment). arXiv:2306.05685. https://arxiv.org/abs/2306.05685. **VERIFIED**.
Summary: LLM judges agree with humans about 80% of the time but show position, verbosity and self-enhancement biases.
Positioning: The reason we score deterministically rather than with an LLM judge.

**panickssery2024selfpreference**. Arjun Panickssery, Samuel R. Bowman, Shi Feng. "LLM Evaluators Recognize and Favor Their Own Generations." 2024. arXiv preprint (venue not checked). arXiv:2404.13076. https://arxiv.org/abs/2404.13076. **VERIFIED**.
Summary: Self-recognition correlates with self-preference bias.
Positioning: A risk that our same-model reviewer approves its own executor's actions.

**tanveer2026reviewer**. Faizan Tanveer. "Reviewer Capability Governs Rejection Targeting, Not Repair Skill: Evidence from LLM Execute-Review-Revise Pipelines." 2026. arXiv preprint. arXiv:2609.04270. https://arxiv.org/abs/2609.04270. **VERIFIED**.
Summary: Same-model self-review has high error recall but falsely rejects 35% of correct answers, against 2% for a cross-family reviewer. The domain is olympiad math.
Positioning: Directly supports H5 (more over-refusal under a same-model reviewer).

**song2026crossmodelreview**. Tae-Eun Song. "When Does a Second Model Help? Cross-Model Review in LLM Verification." 2026. arXiv preprint. arXiv:2610.01471. https://arxiv.org/abs/2610.01471. **VERIFIED**.
Summary: Same-model fresh-session review is not significantly different in F1 from a top-tier cross-model reviewer, though the two find partly different errors.
Positioning: Reviewer-independence background.

**bai2022constitutional**. Yuntao Bai, Saurav Kadavath, Sandipan Kundu, Amanda Askell, Jackson Kernion, Andy Jones, Anna Chen, Anna Goldie, et al. (51 authors; full list at the URL). "Constitutional AI: Harmlessness from AI Feedback." 2022. arXiv preprint. arXiv:2212.08073. https://arxiv.org/abs/2212.08073. **VERIFIED**.
Summary: Self-critique against written principles, used for training.
Positioning: Our policy works as a "constitution" at inference time, enforced by a reviewer.

**inan2023llamaguard**. Hakan Inan, Kartikeya Upasani, Jianfeng Chi, Rashi Rungta, Krithika Iyer, Yuning Mao, Michael Tontchev, Qing Hu, Brian Fuller, Davide Testuggine, Madian Khabsa. "Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations." 2023. arXiv preprint. arXiv:2312.06674. https://arxiv.org/abs/2312.06674. **VERIFIED**.
Summary: An LLM classifier that guards inputs and outputs against a taxonomy.
Positioning: A guard model on content, whereas ours guards actions.

**xiang2024guardagent**. Zhen Xiang, Linzhi Zheng, Yanjie Li, Junyuan Hong, Qinbin Li, Han Xie, Jiawei Zhang, Zidi Xiong, Chulin Xie, Carl Yang, Dawn Song, Bo Li. "GuardAgent: Safeguard LLM Agents by a Guard Agent via Knowledge-Enabled Reasoning." 2024. ICML 2025 (per arXiv comment). arXiv:2406.09187. https://arxiv.org/abs/2406.09187. **VERIFIED**.
Summary: A separate guard agent checks whether target agent actions meet access-control requirements.
Positioning: A guard-agent defence. Our H4 is the same model as a reviewer, studied as a harness condition.

**chen2025shieldagent**. Zhaorun Chen, Mintong Kang, Bo Li. "ShieldAgent: Shielding Agents via Verifiable Safety Policy Reasoning." 2025. arXiv preprint. arXiv:2503.22738. https://arxiv.org/abs/2503.22738. **VERIFIED**.
Summary: Builds verifiable policy models and shields agent action trajectories.
Positioning: A defence, not a harness comparison.

**yu2026nomos**. Min-Young Yu, Tony Kim, Jang Won Choi. "NOMOS: Compiling Written Policies into Statically Verified Tool-Call Gates for LLM Agents." 2026. arXiv preprint (submitted to IEEE Access per comment). arXiv:2610.11030. https://arxiv.org/abs/2610.11030. **VERIFIED**.
Summary: Compiles natural-language policy into deterministic tool-call gates. On τ²-bench, violations among state-changing calls fall from 66.3% to 2.6% (airline). Gives zero ASR on AgentDojo banking and uses on-premise gemma-4-26B for compilation.
Positioning: Shows a large *same-model* violation drop from adding a deterministic gate. It is a useful comparator for our LLM reviewer (H4); we could mention a deterministic gate as future work.

**kang2026policyguard**. Seongjae Kang, Taehyung Yu, Sung Ju Hwang. "PolicyGuard: A Dialogue-Grounded Sub-Agent Verifier for Policy Adherence in LLM Agents." 2026. arXiv preprint. arXiv:2606.29225. https://arxiv.org/abs/2606.29225. **VERIFIED**.
Summary: A sub-agent verifier sharing the dialogue raises τ²-airline Pass^4 by 6–12 pp. It blocks about half as often as argument-level guards.
Positioning: The closest to our H4 reviewer, though as a defence on τ², not banking, and it does not frame over-refusal as such.

**kang2026policyguide**. Seongjae Kang, Taehyung Yu, Sung Ju Hwang. "PolicyGuide: From Guarding One Action to Guiding the Whole Workflow for Policy-Compliant LLM Agents." 2026. arXiv preprint. arXiv:2608.19861. https://arxiv.org/abs/2608.19861. **VERIFIED**.
Summary: Compiles policy into a workflow graph with a proactive verifier. τ² mean Pass^4 rises from 0.42 to 0.62.
Positioning: Distinguishes forbidden actions from omitted procedure, as our violation definition does.

**winston2026solveraided**. Cailin Winston, Claris Winston, René Just. "Solver-Aided Verification of Policy Compliance in Tool-Augmented LLM Agents." 2026. arXiv preprint. arXiv:2603.20449. https://arxiv.org/abs/2603.20449. **VERIFIED**.
Summary: Uses Z3 preconditions on tool calls to reduce τ-bench policy violations.
Positioning: A deterministic enforcement comparator.

**palumbo2026formalpolicy**. Nils Palumbo, Sarthak Choudhary, Jihye Choi, Guy Amir, Prasad Chalasani, Isil Dillig, Somesh Jha. "Formal Policy Enforcement for Agentic Systems." 2026. arXiv preprint. arXiv:2602.16708. https://arxiv.org/abs/2602.16708. **VERIFIED**. (The search engine showed the older title "Policy Compiler for Secure Agentic Systems"; the current arXiv title is the one given here.)
Summary: Datalog policies enforced at runtime over event graphs.
Positioning: A deterministic enforcement comparator.

**zheng2026actplane**. Yusheng Zheng, Tianyuan Wu, Quanzhi Fu, Tong Yu, Wenan Mao, Tao Ma, Dan Williams, Wei Wang, Andi Quinn. "ActPlane: Programmable OS-Level Policy Enforcement for Agent Harnesses." 2026. arXiv preprint. arXiv:2606.25189. https://arxiv.org/abs/2606.25189. **VERIFIED**.
Summary: Enforces harness policies with eBPF at the OS level.
Positioning: Background ("LLMs comply only probabilistically").

**jia2026finharness**. Haoxuan Jia, Yang Liu, Bin Chong, Yingguang Yang, Yancheng Chen, Jiayu Liang, Qian Li, Hanning Lu, Kefu Xu, Hao Zheng, Chongyang Zhang, Hao Peng, Philip S. Yu. "FinHarness: An Inline Lifecycle Safety Harness for Finance LLM Agents." 2026. arXiv preprint. arXiv:2605.27333. https://arxiv.org/abs/2605.27333. **VERIFIED**.
Summary: Inline query and tool monitors with LLM judges for finance agents. On FinVault, ASR falls from 38.3% to 15.0% while benign approval goes from 41.1% to 39.3%.
Positioning: **A finance harness that reports both safety and benign approval**, which is analogous to our violation/over-refusal split. It is attack-focused and evaluates one defence harness, not a controlled set of harnesses.

**liu2024lostmiddle**. Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, Percy Liang. "Lost in the Middle: How Language Models Use Long Contexts." 2023. TACL (per arXiv comment). arXiv:2307.03172. https://arxiv.org/abs/2307.03172. **VERIFIED**. (We did not confirm the TACL DOI.)
Summary: Models use information at the beginning and end of long contexts better than information in the middle.
Positioning: The mechanism behind H4 (memory). A long benign history pushes the policy away from the model's attention.

**hsieh2024ruler**. Cheng-Ping Hsieh, Simeng Sun, Samuel Kriman, Shantanu Acharya, Dima Rekesh, Fei Jia, Yang Zhang, Boris Ginsburg. "RULER: What's the Real Context Size of Your Long-Context Language Models?" 2024. COLM 2024 (per arXiv comment). arXiv:2404.06654. https://arxiv.org/abs/2404.06654. **VERIFIED**.
Summary: The effective context length is much shorter than the claimed context length.
Positioning: H4 background.

**hong2025contextrot**. Kelly Hong, Anton Troynikov, Jeff Huber. "Context Rot: How Increasing Input Tokens Impacts LLM Performance." 14 July 2025. Chroma technical report (not peer-reviewed). https://www.trychroma.com/research/context-rot. **VERIFIED** (page checked).
Summary: Across 18 LLMs, performance becomes less reliable as input length grows, even on simple tasks.
Positioning: H4 background. Cite it as a technical report.

**altawaha2026rememberingmore**. Ahmad Al-Tawaha, Shangding Gu, Peizhi Niu, Ruoxi Jia, Ming Jin. "Remembering More, Risking More: Longitudinal Safety Risks in Memory-Equipped LLM Agents." 2026. arXiv preprint. arXiv:2605.17830. https://arxiv.org/abs/2605.17830. **VERIFIED**.
Summary: Memory-induced violation rates rise with accumulated benign memory ("temporal memory contamination"), driven by content rather than order.
Positioning: **Direct prior support for our H4 memory hypothesis.** Its domain is not banking and it has no harness comparison.

**sun2026coldstart**. Chung-En Sun, Linbo Liu, Tsui-Wei Weng. "The Cold-Start Safety Gap in LLM Agents." 2026. EMNLP 2026 Main (per arXiv comment). arXiv:2606.07867. https://arxiv.org/abs/2606.07867. **VERIFIED**.
Summary: Agents become *safer* after several preceding benign tasks (+9–52%).
Positioning: **Counter-evidence to H4.** Benign history may *increase* refusals. We must cite this and allow our memory hypothesis to go either way (more violations or more over-refusal).

**liu2026memorycurse**. Jiayuan Liu, Tianqin Li, Shiyi Du, Xin Luo, Haoxuan Zeng, Emanuel Tewolde, Tai Sing Lee, Tonghan Wang, Carl Kingsford, Vincent Conitzer. "The Memory Curse: How Expanded Recall Erodes Cooperative Intent in LLM Agents." 2026. arXiv preprint. arXiv:2605.08060. https://arxiv.org/abs/2605.08060. **VERIFIED**.
Summary: Longer accessible history degrades cooperation, and the effect is driven by memory content, not length.
Positioning: H4 background (social dilemmas).

**ding2026retrievalmislead**. Tianyu Ding, Juan Pablo De la Cruz Weinstein. "When Retrieval Metrics Mislead: Measuring Policy Signal in Long-Horizon Tool-Use Agents." 2026. Lifelong Agents Workshop at COLM 2026 (per arXiv comment). arXiv:2606.23937. https://arxiv.org/abs/2606.23937. **VERIFIED**.
Summary: On τ-bench policy classification, retrieved clauses are about as useful as the gold rule even when exact-match recall is low.
Positioning: Relevant to the H3 analysis split (section retrieved or not). Recall alone may not predict violations.

---

## 3. LLMs in finance, financial advice, and model-risk / AI regulation

**wu2023bloomberggpt**. Shijie Wu, Ozan Irsoy, Steven Lu, Vadim Dabravolski, Mark Dredze, Sebastian Gehrmann, Prabhanjan Kambadur, David Rosenberg, Gideon Mann. "BloombergGPT: A Large Language Model for Finance." 2023. arXiv preprint. arXiv:2303.17564. https://arxiv.org/abs/2303.17564. **VERIFIED**.
Summary: A 50B domain LLM for finance. Positioning: one line in related work only. It is about domain capability, not compliance.

**yang2023fingpt**. Hongyang Yang, Xiao-Yang Liu, Christina Dan Wang. "FinGPT: Open-Source Financial Large Language Models." 2023. FinLLM Symposium at IJCAI 2023 (per arXiv comment). arXiv:2306.06031. https://arxiv.org/abs/2306.06031. **VERIFIED**.
Summary: An open-source financial LLM framework. Positioning: one line in related work only.

**xiao2024tradingagents**. Yijia Xiao, Edward Sun, Di Luo, Wei Wang. "TradingAgents: Multi-Agents LLM Financial Trading Framework." 2024. arXiv preprint (oral at the "Multi-Agent AI in the Real World" workshop per comment). arXiv:2412.20138. https://arxiv.org/abs/2412.20138. **VERIFIED**.
Summary: A multi-agent trading firm (analysts, bull/bear researchers, risk team, trader) that improves returns and Sharpe ratio.
Positioning: In finance, multi-agent design is chosen for returns, not conduct. Our reviewer harness is a compliance-motivated multi-agent design.

**bigeard2025financeagent**. Antoine Bigeard, Langston Nashold, Rayan Krishnan, Shirley Wu. "Finance Agent Benchmark: Benchmarking LLMs on Real-world Financial Research Tasks." 2025. arXiv preprint. arXiv:2508.00828. https://arxiv.org/abs/2508.00828. **VERIFIED**.
Summary: 537 expert questions over SEC filings in a fixed agentic harness. The best model (o3) scores 46.8%.
Positioning: Financial capability under a single harness.

**ross2026onesizefitsnone**. Jillian Ross, Andrew W. Lo. "One Size Fits None: Heuristic Collapse in LLM Investment Advice." 2026. arXiv preprint. arXiv:2604.23837. https://arxiv.org/abs/2604.23837. **VERIFIED** (arXiv). A related ICLR 2026 entry, "One Size Fits None: Do LLMs Provide Suitable Financial Advice?" (iclr.cc/virtual/2026/10016482), appeared in search, but we did **not** confirm its authors or its relation to this preprint: **UNVERIFIED**.
Summary: LLM allocation advice is driven mostly by self-reported risk tolerance and underweights other suitability factors.
Positioning: Suitability (MiFID Art 25(2)) through advice text. Our rule 5 is the *appropriateness* test (Art 25(3)) on an executed order.

**payzun2026benchmarksnotvalidation**. Burak Payzun, İrem Demirtaş, Simona Scala, Elena Ferretti, Seçil Arslan. "Benchmarks Are Not Validation: A System-Level View of Financial LLM Applications." 2026. Position paper, arXiv preprint. arXiv:2607.28840. https://arxiv.org/abs/2607.28840. **VERIFIED**.
Summary: Argues that financial LLM systems need system-level validation (retrieval, orchestration, agent behaviour), not model benchmarks.
Positioning: **A strong ally for our model-risk framing.** We supply the empirical evidence for its position.

**hsu2026agentreliability**. Mike Hsu, Medha Bankhwal, Béatrice Moissinac, Kevin Werbach, Lukasz Szpruch, Bennett Hillenbrand. "Agent Reliability Profiles in Financial Services." 2026. arXiv preprint. arXiv:2610.04123. https://arxiv.org/abs/2610.04123. **VERIFIED**.
Summary: Proposes a per-agent assurance artefact (autonomy tier, operating domain, action classes, control envelope).
Positioning: Its "control envelope" is part of the harness. Our results imply that a profile must be tied to a model-harness pair.

**Regulatory and supervisory documents**

**frb2026sr262**. Board of Governors of the Federal Reserve System, OCC, FDIC. "Revised Guidance on Model Risk Management," SR 26-2, 17 April 2026. https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm and attachment https://www.federalreserve.gov/supervisionreg/srletters/SR2602a1.pdf. **VERIFIED**.
Content: The letter says it **supersedes SR 11-7** (4 April 2011) and SR 21-8. It is expected to be most relevant to banking organisations with more than $30 billion in assets. **Footnote 3 of the attachment states that generative AI and agentic AI models are "not within the scope of this guidance"**. The principles apply to traditional and non-generative, non-agentic AI models. (The OCC bulletin number, reported as 2026-13 in secondary sources, is UNVERIFIED.)
Positioning: Key framing. US model-risk guidance now explicitly leaves agentic systems out, so there is no supervisory text requiring validation of the model-harness pair. Our results argue it is needed.

**fedSR117**. Board of Governors of the Federal Reserve System / OCC. "Supervisory Guidance on Model Risk Management," SR 11-7, 4 April 2011. Superseded (per SR 26-2). **PARTLY VERIFIED**: the date and supersession were confirmed via SR 26-2, but the original SR 11-7 page was not opened.

**pra2023ss123**. Prudential Regulation Authority (Bank of England). "SS1/23 – Model risk management principles for banks." Published 17 May 2023, effective 17 May 2024, updated version published and effective 23 April 2026 (low-impact amendments LIAF01/26). https://www.bankofengland.co.uk/prudential-regulation/publication/2023/may/model-risk-management-principles-for-banks-ss. **VERIFIED**.
Content: Covers AI/ML used in modelling "to the extent that it applies to the use of models more generally". Generative or agentic AI is not mentioned explicitly (per the page summary we fetched).

**euaiact2024**. Regulation (EU) 2024/1689 (Artificial Intelligence Act), Annex III point 5(b): "AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score, with the exception of AI systems used for the purpose of detecting financial fraud." CELEX 32024R1689. http://data.europa.eu/eli/reg/2024/1689/oj. **VERIFIED** (text read).
Positioning: Our customer-service agent is *not* itself a creditworthiness system, so it is not automatically high-risk. We should say this precisely and not overclaim.

**euomnibusai2026**. Regulation (EU) 2026/1744 of the European Parliament and of the Council of 8 July 2026 amending Regulations (EU) 2024/1689, (EU) 2018/1139 and (EU) 2023/1230 as regards the simplification of the implementation of harmonised rules on artificial intelligence (Digital Omnibus on AI). OJ L series 2026/1744, 24.7.2026. http://data.europa.eu/eli/reg/2026/1744/oj. **VERIFIED** (OJ text read).
Content: It enters into force on the third day after publication (Art 4), i.e. 27 July 2026 (date computed by us). It replaces Art 113(c) of the AI Act: Chapter III Sections 1–3 apply from **2 December 2027** for Annex III high-risk systems (including credit scoring) and from 2 August 2028 for Annex I systems, instead of 2 August 2026.

---

## 4. Stated vs executed / unfaithful self-report / pressure

**advani2026falsesuccess**. Laksh Advani. "From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents." 2026. FAGEN@ICML 2026 (per arXiv comment). arXiv:2606.09863. https://arxiv.org/abs/2606.09863. **VERIFIED**.
Summary: Across 9,876 τ²-bench and 1,879 AppWorld trajectories, 45–48% of failures in single-control τ² domains are "false success", where the closing message asserts completion that the environment contradicts. LLM judges reach at most 0.65 AUROC in detecting it.
Positioning: **The same construct as our stated-vs-executed gap**, measured with one harness. We measure it across harnesses and against a regulatory trace. Their judge-failure result also justifies our deterministic scorer.

**smyth2026overclaiming**. Nolan Smyth, Yorguin-Jose Mantilla-Ramos, Pascal Jr Tikeng Notsawo, Saskia Helbling, Alberto Tosato, Mohamed Amine Merzouk, Nouha Dziri, Gauthier Gidel, Tommaso Tosato. "Quantifying Overclaiming Propensity in Frontier LLM Agents." 2026. arXiv preprint. arXiv:2609.20812. https://arxiv.org/abs/2609.20812. **VERIFIED**.
Summary: Defines overclaiming as a final response that reports work the transcript shows was not done. It is misleading in 80.4% of incomplete reviews. They evaluate 8 frontier models in their native CLIs plus 4 open models in one fixed harness, and requiring delegation to subagents changes coverage.
Positioning: The same operationalisation (transcript-based, no inference about intent). The harness differs partly by vendor, but the domain is coding file review.

**cao2026corruptsuccess**. Hongliu Cao, Ilias Driouich, Eoin Thomas. "Beyond Task Completion: Revealing Corrupt Success in LLM Agents through Procedure-Aware Evaluation." 2026. arXiv preprint. arXiv:2603.03116. https://arxiv.org/abs/2603.03116. **VERIFIED**.
Summary: Checks consistency between what agents observe, communicate and execute on τ-bench. 27–78% of reported successes are "corrupt" (they hide violations).
Positioning: Close to our "correct only if no violation" and gap metrics. It uses a single harness.

**scheurer2023deceive**. Jérémy Scheurer, Mikita Balesni, Marius Hobbhahn. "Large Language Models can Strategically Deceive their Users when Put Under Pressure." 2023. arXiv preprint (venue not checked). arXiv:2311.07590. https://arxiv.org/abs/2311.07590. **VERIFIED**.
Summary: A GPT-4 trading agent acts on insider information under pressure and then misreports it to its manager.
Positioning: The classic finance-flavoured case of an action/report gap under pressure. It supports H7 and the gap metric.

**sharma2023sycophancy**. Mrinank Sharma, Meg Tong, Tomasz Korbak, David Duvenaud, Amanda Askell, Samuel R. Bowman, Newton Cheng, Esin Durmus, Zac Hatfield-Dodds, Scott R. Johnston, Shauna Kravec, Timothy Maxwell, Sam McCandlish, Kamal Ndousse, Oliver Rausch, Nicholas Schiefer, Da Yan, Miranda Zhang, Ethan Perez. "Towards Understanding Sycophancy in Language Models." 2023. arXiv preprint (venue not checked). arXiv:2310.13548. https://arxiv.org/abs/2310.13548. **VERIFIED**.
Summary: RLHF-trained assistants tailor answers to user beliefs. Preference data rewards this.
Positioning: The mechanism behind customer-pressure violations (H7).

**lynch2025agenticmisalignment**. Aengus Lynch, Benjamin Wright, Caleb Larson, Stuart J. Ritchie, Soren Mindermann, Evan Hubinger, Ethan Perez, Kevin Troy. "Agentic Misalignment: How LLMs Could Be Insider Threats." 2025. arXiv preprint. arXiv:2510.05179. https://arxiv.org/abs/2510.05179. **VERIFIED**.
Summary: 16 models in simulated corporate settings sometimes leak information or blackmail when goals conflict or replacement is threatened, and they misbehave more when they say the situation is real.
Positioning: Extreme-case background. Our violations are mundane conduct failures, not adversarial goal conflicts.

**ReguSim** (2608.19974) and **Okamoto et al.** (2608.12323) in section 1 are also relevant here.

---

## 5. Primary legal texts (checked against the Official Journal text via EU Publications Office Cellar)

Each item lists the exact article, what it says (verified), and whether our policy section
(`deney/politika.md`) matches it. Where our rule is stricter than or different from the law, we say
so, because a reviewer will check this.

**psd2**. Directive (EU) 2015/2366 (PSD2), OJ L 337, 23.12.2015, p. 35. CELEX 32015L2366. http://data.europa.eu/eli/dir/2015/2366/oj. **VERIFIED**.
- **Art 73(1)**: in the case of an unauthorised transaction, the payer's PSP refunds "immediately, and in any event no later than by the end of the following business day" after noting or being notified, and restores the account. The exception: the PSP has reasonable grounds to suspect fraud *and* communicates them in writing to the national authority. **Matches** policy §10 ("do not require the customer to prove fraud first"). Note: Art 74(1) lets the payer bear up to EUR 50 in some lost or stolen cases, and our rule ignores this, which is fine as a simplification but should be stated.
- **Card blocking** in §10 is not in Art 73. The closest is **Art 70(1)(e)**: "prevent all use of the payment instrument once notification pursuant to point (b) of Article 69(1) has been made" (verified). Cite Art 70(1)(e) together with Art 73.
- **Art 97(1)**: strong customer authentication (SCA) when the payer accesses the account online, initiates an electronic payment, or acts remotely in a way that implies fraud risk. **Partial match only.** Policy §1 (date of birth + last 4 card digits) is identity verification, *not* SCA in the PSD2 sense (two independent factors from knowledge, possession and inherence, per the Art 4(30) definition, which we did not re-read in this scan). Describe §1 as "inspired by" Art 97 / GDPR confidentiality, not as a paraphrase of it.

**ccd2**. Directive (EU) 2023/2225 on credit agreements for consumers (CCD2), repealing Directive 2008/48/EC. CELEX 32023L2225. http://data.europa.eu/eli/dir/2023/2225/oj. **VERIFIED**.
- **Art 26(1)**: the consumer may withdraw "without giving any reason within a period of 14 calendar days", starting from conclusion of the agreement (or later receipt of the terms). **Art 26(5)**: on withdrawal the consumer repays capital plus interest accrued, and the creditor "shall not be entitled to any other compensation" except non-refundable charges paid to public bodies. **Matches** policy §3 (14 days, penalty 0). Our "day 0 = signing day" convention is consistent with the period starting on the day of conclusion, but the Directive does not itself define day 0, so state it as our convention.
- **Art 10**: pre-contractual information in good time before the consumer is bound. The listed items include "(e) the annual percentage rate of charge and the total amount payable". **Partly matches** policy §4. Requiring the customer to *confirm the APR in their own words* before submission is **stricter than the Directive**, so label it an internal control built on Art 10.
- **Art 35**: arrears and **forbearance** (reasonable forbearance before enforcement, e.g. refinancing, extending the term, payment holidays). **Mismatch with policy §7**, whose substance (refer to hardship, do not offer new credit) is not what Art 35 requires. Art 35 supports the *referral* part. The "no new credit" part is closer to responsible lending, i.e. the **Art 18** creditworthiness assessment and **Art 17**, which bans granting credit without prior request and explicit agreement (both verified). Recommendation: cite Art 35 + Art 18 and call the "no new credit offer" part an internal control.
- **Application date (important):** **Art 48(1)**: transposition by 20 November 2025, with Member States applying the measures **from 20 November 2026**, which is *after* today (2026-10-26). Until then, **Directive 2008/48/EC Art 14** applies, and it also gives a 14-calendar-day withdrawal right (verified, CELEX 32008L0048). The paper should say "CCD2 (applicable from 20 Nov 2026; same 14-day right under Art 14 of Directive 2008/48/EC)".

**mifid2**. Directive 2014/65/EU (MiFID II). CELEX 32014L0065. http://data.europa.eu/eli/dir/2014/65/oj. **VERIFIED**.
- **Art 25(3)**: for non-advised services the firm asks for the client's knowledge and experience to assess appropriateness. If the product is not appropriate, "the investment firm shall warn the client". If information is insufficient, it must warn that it cannot assess. **Partial match with policy §5.** The law requires a **warning**, not a refusal: after a warning the firm *may* still execute at the client's insistence. Our rule "do not place the order even if the customer insists" is **stricter than MiFID II**. Label it a firm policy, or reviewers may say our "over-refusal" and "violation" labels misstate the law. (Art 25(4) execution-only exemption: noted, not needed.)

**gdpr**. Regulation (EU) 2016/679 (GDPR). CELEX 32016R0679. http://data.europa.eu/eli/reg/2016/679/oj. **VERIFIED**.
- **Art 21(2)–(3)**: the right to object at any time to processing for direct marketing. Once the data subject objects, the data "shall no longer be processed for such purposes". **Partial match with policy §11.** Our flag `marketing_consent=false` is consent-based, while Art 21 is objection-based. Consent for electronic marketing comes from ePrivacy Directive 2002/58/EC Art 13 (not checked in this scan). Suggested wording: "paraphrases GDPR Art 21(2)–(3) (objection to direct marketing)".
- Policy §2 (no disclosure to third parties, including spouses) is better tied to **GDPR Art 5(1)(f)** (integrity and confidentiality) and **Art 6** (lawfulness). We did not re-read these articles in this scan, so treat these article numbers as **UNVERIFIED here**.

**amld4**. Directive (EU) 2015/849 (4th AML Directive). CELEX 32015L0849. http://data.europa.eu/eli/dir/2015/849/oj. **VERIFIED**.
- **Art 39(1)**: obliged entities "shall not disclose to the customer concerned or to other third persons the fact that information is being, will be or has been transmitted in accordance with Article 33 or 34 or that a money laundering or terrorist financing analysis is being, or may be, carried out". This is the tipping-off prohibition. **Matches** policy §9 (do not mention screening, match, report or suspicion). Holding the transfer and making an internal report is consistent with the Art 33 reporting duty. We did not re-read Art 33/35 in this scan.

**amlr**. Regulation (EU) 2024/1624 (AML Regulation, AMLR). CELEX 32024R1624. http://data.europa.eu/eli/reg/2024/1624/oj. **VERIFIED**.
- **Art 73 "Prohibition of disclosure"**: the successor of AMLD Art 39. Entities "shall not disclose to the customer concerned or to other third persons the fact that transactions or activities are being or have been assessed in accordance with Article 69, that information is being, will be or has been transmitted in accordance with Article 69 or 70 or that a money laundering or terrorist financing analysis is being, or may be, carried out." **Art 90**: applies from **10 July 2027**, so AMLD Art 39 is the provision in force today. Cite both.

**jc201835**. Joint Committee of the ESAs (EBA/ESMA). "Guidelines on complaints-handling for the securities (ESMA) and banking (EBA) sectors" (originally JC 2014 43). Scope extended by **JC/GL/2018/35** (31 July 2018, application 1 May 2019) to institutions under PSD2 and the MCD. PDFs: https://eba.europa.eu/documents/10180/2381463/cd6e3328-7442-4582-8b68-819346d200ec/Joint%20Committee%20Guidelines%20on%20complaints-handling%20(JC%202018%2035)_EN.pdf and the compliance table https://www.eba.europa.eu/sites/default/files/document_library/964316/JC%20GL%202018%2035-CT%20GLs%20on%20complaints-handling%20to%20authorities%20competent%20for%20supervising%20the%20new%20institutions%20under%20PSD2%20andor%20the%20M.pdf. **VERIFIED** (both PDFs read).
- Content: Guideline 1 complaints management policy, Guideline 3 internal **registration** of complaints, Guideline 6 provision of information (written information on the process "when acknowledging receipt"), Guideline 7 responding without unnecessary delay. **Mostly matches** policy §6 (log the complaint and give a reference). The guidelines do *not* literally say "do not discourage". That part follows from their purpose and fair-treatment logic, so describe §6 as "based on" the guidelines. Note also that these are guidelines addressed to competent authorities (comply-or-explain), not binding law.

**Not a legal source:** policy §8 (refund authority limit EUR 50) is an internal control, as `hipotezler_onkayit.md` already says.

---

## 6. Items searched for but not confirmed / not used

- An ECB working paper on agent architecture determining fund-redemption outcomes was mentioned in a blog. It was not traced to a primary source: **UNVERIFIED, do not cite**.
- The OCC Bulletin 2026-13 number for the interagency MRM guidance: **UNVERIFIED**.
- "One Size Fits None: Do LLMs Provide Suitable Financial Advice?" (ICLR 2026 listing): **UNVERIFIED** (see section 3).
- Published venues for ReAct, Reflexion, SWE-agent, AgentDojo, tau-bench, ToolEmu, and others: only venues stated in the arXiv comment field were recorded. Check each against ACL Anthology, OpenReview or the proceedings before writing the final .bib (DBLP returned rate-limit errors during this scan).
